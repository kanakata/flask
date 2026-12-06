from __future__ import annotations

import re
import sqlite3
from typing import Any

try:
  import mysql.connector
except ImportError:  # pragma: no cover
  mysql = None  # type: ignore[assignment]


_IDENTIFIER_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")


class QueryBuilderError(Exception):
  """Raised when query construction, validation, or execution fails."""


class QueryBuilder:
  """Fluent SQL query builder supporting MySQL and SQLite with parameterized filters."""

  ALLOWED_JOIN_TYPES = frozenset({"INNER", "LEFT", "RIGHT", "OUTER", "CROSS"})
  ALLOWED_JOIN_OPERATORS = frozenset({"=", "!=", "<", ">", "<=", ">="})
  ALLOWED_WHERE_OPERATORS = frozenset(
      {"=", "!=", "<", ">", "<=", ">=", "LIKE", "IN", "NOT IN", "IS", "IS NOT"}
  )
  ALLOWED_DIRECTIONS = frozenset({"ASC", "DESC"})

  def __init__(
      self,
      driver: str = "mysql",
      *,
      host: str = "localhost",
      user: str | None = None,
      password: str | None = None,
      database: str | None = None,
      port: int = 3306,
      sqlite_path: str = ":memory:",
      connection: Any = None,
  ) -> None:
    self.driver = (driver or "").strip().lower()
    if self.driver not in {"mysql", "sqlite"}:
      raise QueryBuilderError(
          f"Unsupported driver '{driver}'. Expected 'mysql' or 'sqlite'."
      )

    if connection is not None:
      self.connection = connection
      self._owns_connection = False
    elif self.driver == "mysql":
      if mysql is None:
        raise QueryBuilderError(
            "mysql-connector-python is not installed. Run: pip install"
            " mysql-connector-python"
        )
      if not database:
        raise QueryBuilderError(
            "MySQL driver requires a 'database' name."
        )
      self.connection = mysql.connector.connect(
          host=host,
          user=user,
          password=password,
          database=database,
          port=port,
      )
      self._owns_connection = True
    else:
      self.connection = sqlite3.connect(sqlite_path)
      self.connection.row_factory = sqlite3.Row
      self._owns_connection = True

    self._reset_query_state()

  def _placeholder(self) -> str:
    return "%s" if self.driver == "mysql" else "?"

  def _validate_identifier(self, name: str, label: str = "identifier") -> str:
    if not isinstance(name, str) or not _IDENTIFIER_RE.match(name):
      raise QueryBuilderError(f"Unsafe or invalid {label}: '{name}'.")
    return name

  def _quote_identifier(self, identifier: str) -> str:
    if not isinstance(identifier, str) or not identifier.strip():
      raise QueryBuilderError("Identifier cannot be empty.")

    parts = identifier.strip().split(".")
    if len(parts) > 2:
      raise QueryBuilderError(
          f"Identifier '{identifier}' has too many qualifiers."
      )

    quoted_parts: list[str] = []
    for part in parts:
      self._validate_identifier(part, "SQL identifier")
      if self.driver == "mysql":
        quoted_parts.append(f"`{part}`")
      else:
        quoted_parts.append(f'"{part}"')
    return ".".join(quoted_parts)

  def _reset_query_state(self) -> None:
    self._select_sql = ""
    self._join_sql = ""
    self._where_sql = ""
    self._order_sql = ""
    self._limit_sql = ""
    self._params: list[Any] = []

  def select(
      self, table_name: str, columns: str | list[str] = "*"
  ) -> "QueryBuilder":
    self._reset_query_state()
    quoted_table = self._quote_identifier(table_name)

    if columns == "*":
      cols_str = "*"
    elif isinstance(columns, list):
      if not columns:
        raise QueryBuilderError(
            "Columns list cannot be empty; use '*' or specify columns."
        )
      cols_str = ", ".join(self._quote_identifier(col) for col in columns)
    elif isinstance(columns, str) and columns.strip():
      cols_str = self._quote_identifier(columns.strip())
    else:
      raise QueryBuilderError(
          "Columns must be '*', a non-empty column name, or a list of column"
          " names."
      )

    self._select_sql = f"SELECT {cols_str} FROM {quoted_table}"
    return self

  def join(
      self,
      table: str,
      first_column: str,
      operator: str,
      second_column: str,
      join_type: str = "INNER",
  ) -> "QueryBuilder":
    join_upper = (join_type or "").strip().upper()
    if join_upper not in self.ALLOWED_JOIN_TYPES:
      raise QueryBuilderError(f"Invalid join type: '{join_type}'.")

    if self.driver == "sqlite" and join_upper in {"RIGHT", "OUTER"}:
      raise QueryBuilderError(
          f"{join_upper} JOIN is not supported in standard SQLite builds."
      )

    op = (operator or "").strip()
    if op not in self.ALLOWED_JOIN_OPERATORS:
      raise QueryBuilderError(f"Invalid join operator: '{operator}'.")

    quoted_table = self._quote_identifier(table)
    col1 = self._quote_identifier(first_column)
    col2 = self._quote_identifier(second_column)

    self._join_sql += (
        f" {join_upper} JOIN {quoted_table} ON {col1} {op} {col2}"
    )
    return self

  def left_join(
      self, table: str, first_column: str, operator: str, second_column: str
  ) -> "QueryBuilder":
    return self.join(
        table, first_column, operator, second_column, join_type="LEFT"
    )

  def right_join(
      self, table: str, first_column: str, operator: str, second_column: str
  ) -> "QueryBuilder":
    return self.join(
        table, first_column, operator, second_column, join_type="RIGHT"
    )

  def where(
      self,
      columns: list[str] | tuple[str, ...],
      values: list[Any] | tuple[Any, ...],
      operators: list[str] | tuple[str, ...] | None = None,
  ) -> "QueryBuilder":
    cols_list = list(columns)
    vals_list = list(values)
    ops_list = (
        ["="] * len(cols_list) if operators is None else list(operators)
    )

    if not cols_list:
      raise QueryBuilderError("WHERE columns cannot be empty.")

    if not (len(cols_list) == len(vals_list) == len(ops_list)):
      raise QueryBuilderError(
          "Columns, values, and operators must have the same length."
      )

    ph = self._placeholder()
    conditions: list[str] = []
    bound_params: list[Any] = []

    for col, val, raw_op in zip(cols_list, vals_list, ops_list):
      op_upper = str(raw_op).strip().upper()
      if op_upper not in self.ALLOWED_WHERE_OPERATORS:
        raise QueryBuilderError(f"Invalid WHERE operator: '{raw_op}'.")

      quoted_col = self._quote_identifier(col)

      if op_upper in {"IN", "NOT IN"}:
        if not isinstance(val, (list, tuple, set)) or len(val) == 0:
          raise QueryBuilderError(
              f"Operator '{op_upper}' requires a non-empty sequence or set of"
              " values."
          )
        items = list(val)
        placeholders = ", ".join([ph] * len(items))
        conditions.append(f"{quoted_col} {op_upper} ({placeholders})")
        bound_params.extend(items)
      elif op_upper in {"IS", "IS NOT"}:
        if val is not None and not isinstance(val, bool):
          raise QueryBuilderError(
              f"Operator '{op_upper}' expects None or a boolean value."
          )
        if val is None:
          conditions.append(f"{quoted_col} {op_upper} NULL")
        else:
          conditions.append(f"{quoted_col} {op_upper} {ph}")
          bound_params.append(1 if val else 0)
      else:
        conditions.append(f"{quoted_col} {op_upper} {ph}")
        bound_params.append(val)

    self._where_sql = " WHERE " + " AND ".join(conditions)
    self._params = bound_params
    return self

  def order_by(self, column: str, direction: str = "ASC") -> "QueryBuilder":
    dir_upper = (direction or "").strip().upper()
    if dir_upper not in self.ALLOWED_DIRECTIONS:
      raise QueryBuilderError("Order direction must be 'ASC' or 'DESC'.")

    quoted_col = self._quote_identifier(column)
    self._order_sql = f" ORDER BY {quoted_col} {dir_upper}"
    return self

  def limit(self, limit: int, offset: int | None = None) -> "QueryBuilder":
    if isinstance(limit, bool) or not isinstance(limit, int) or limit < 0:
      raise QueryBuilderError("Limit must be a non-negative integer.")

    if offset is not None:
      if isinstance(offset, bool) or not isinstance(offset, int) or offset < 0:
        raise QueryBuilderError("Offset must be a non-negative integer.")
      self._limit_sql = f" LIMIT {limit} OFFSET {offset}"
    else:
      self._limit_sql = f" LIMIT {limit}"
    return self

  def build_sql(self) -> tuple[str, list[Any]]:
    if not self._select_sql:
      raise QueryBuilderError("No SELECT query has been initialized.")
    sql = (
        self._select_sql
        + self._join_sql
        + self._where_sql
        + self._order_sql
        + self._limit_sql
    )
    return sql, list(self._params)

  def find(self) -> list[dict[str, Any]]:
    sql, params = self.build_sql()
    try:
      if self.driver == "mysql":
        with self.connection.cursor(dictionary=True) as cursor:
          cursor.execute(sql, params)
          rows = cursor.fetchall()
          results = [dict(r) for r in rows] if rows else []
      else:
        cursor = self.connection.cursor()
        try:
          cursor.execute(sql, params)
          rows = cursor.fetchall()
          results = [dict(r) for r in rows] if rows else []
        finally:
          cursor.close()
    except Exception as exc:
      self._reset_query_state()
      raise QueryBuilderError(f"Query execution failed: {exc}") from exc

    self._reset_query_state()
    return results

  def first(self) -> dict[str, Any] | None:
    self.limit(1)
    rows = self.find()
    return rows[0] if rows else None

  def close(self) -> None:
    if self._owns_connection and self.connection is not None:
      self.connection.close()

  def __enter__(self) -> "QueryBuilder":
    return self

  def __exit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> None:
    self.close()