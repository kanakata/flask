# `QueryBuilder` Usage Guide

`QueryBuilder` provides a fluent, parameterized SQL `SELECT` interface for both **SQLite** (via Python's built-in `sqlite3`) and **MySQL** (via `mysql-connector-python`). It returns rows as `list[dict[str, Any]]` across both drivers and resets query state after each execution.

## Installation

For SQLite only, no external packages are required (`sqlite3` is in the Python standard library).

For MySQL support:

```bash
pip install mysql-connector-python
```

## Connecting & Context Manager

Use `with QueryBuilder(...)` so connections owned by the builder are closed automatically when the block exits.

### SQLite (File or In-Memory)

```python
from query_builder import QueryBuilder

# File-backed database
with QueryBuilder(driver="sqlite", sqlite_path="analytics.db") as qb:
  qb.connection.execute(
      "CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, email TEXT,"
      " status TEXT)"
  )
  qb.connection.execute(
      "INSERT INTO users (email, status) VALUES (?, ?)",
      ("ada@example.com", "active"),
  )
  qb.connection.commit()

  rows = qb.select("users", ["id", "email"]).where(["status"], ["active"]).find()
  print(rows)

# In-memory database for quick tests
mem_qb = QueryBuilder(driver="sqlite", sqlite_path=":memory:")
```

### MySQL

```python
import os
from query_builder import QueryBuilder

with QueryBuilder(
    driver="mysql",
    host=os.getenv("DB_HOST", "localhost"),
    user=os.getenv("DB_USER", "root"),
    password=os.getenv("DB_PASSWORD", ""),
    database=os.getenv("DB_NAME", "app_db"),
    port=int(os.getenv("DB_PORT", "3306")),
) as qb:
  rows = qb.select("orders").limit(10).find()
  print(rows)
```

## Query Methods

### `select(table_name, columns="*")`

Starts a new query and resets any previous query state (`JOIN`, `WHERE`, `ORDER BY`, `LIMIT`).

```python
qb.select("employees")
qb.select("employees", ["id", "email", "department"])
qb.select("employees", "email")
```

### `join`, `left_join`, `right_join`

Adds join clauses with validated join types (`INNER`, `LEFT`, `RIGHT`, `OUTER`, `CROSS`) and comparison operators (`=`, `!=`, `<`, `>`, `<=`, `>=`).

```python
rows = (
    qb.select("orders", ["orders.id", "customers.name", "orders.total"])
    .left_join("customers", "orders.customer_id", "=", "customers.id")
    .find()
)
```

> **Note:** Standard SQLite builds do not support `RIGHT JOIN` or `FULL OUTER JOIN`; use `LEFT JOIN` or `INNER JOIN` in SQLite.

### `where(columns, values, operators=None)`

Builds parameterized `AND` conditions using `%s` for MySQL and `?` for SQLite. Supported operators include `=`, `!=`, `<`, `<=`, `>`, `>=`, `LIKE`, `IN`, `NOT IN`, `IS`, and `IS NOT`.

```python
# Equality (default operator is "=")
rows = qb.select("sales").where(["region", "status"], ["Nairobi", "paid"]).find()

# Custom operators, IN lists, and NULL checks
rows = (
    qb.select("sales")
    .where(
        ["amount", "region", "channel", "deleted_at"],
        [100.0, ["Nairobi", "Mombasa"], "%web%", None],
        [">=", "IN", "LIKE", "IS"],
    )
    .find()
)
```

### `order_by(column, direction="ASC")` & `limit(limit, offset=None)`

```python
page_2 = (
    qb.select("events")
    .where(["severity"], ["high"])
    .order_by("created_at", "DESC")
    .limit(25, offset=25)
    .find()
)
```

### `find()`, `first()`, and `build_sql()`

* `find()` executes the query, resets builder state, and returns `list[dict[str, Any]]`.
* `first()` sets `LIMIT 1`, runs `find()`, and returns the first row `dict` or `None` if empty.
* `build_sql()` returns `(sql_string, params_list)` without executing the query.

```python
sql, params = qb.select("users").where(["active"], [1]).build_sql()
single_user = qb.select("users").where(["id"], [42]).first()
```

## Error Handling & Security Notes

* **Identifier validation:** Table and column names are checked against `^[A-Za-z_][A-Za-z0-9_]*$` (optionally `table.column`) and quoted before interpolation so untrusted column names cannot inject raw SQL.
* **Value parameterization:** Filter values are always passed as bound query parameters rather than interpolated into SQL strings.
* **Exceptions:** Invalid inputs or database errors raise `QueryBuilderError`.