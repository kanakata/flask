from typing import Any

from werkzeug.security import check_password_hash, generate_password_hash, gen_salt


class AuthError(Exception):
  """Raised when an authentication or user-management operation fails."""


class Auth:
  """Handles user authentication, credential hashing, and CRUD operations."""

  def __init__(self, db: Any, users_table: str = "users") -> None:
    self.db = db
    self.users_table = users_table

  @staticmethod
  def normalize_email(email: str) -> str:
    return (email or "").strip().lower()

  @staticmethod
  def hash_password(password: str, salt: str | None = None) -> str:
    """Hashes a password using Werkzeug's generate_password_hash."""
    if not password:
      raise ValueError("Password cannot be empty.")
    if salt is not None:
      return generate_password_hash(password, salt=salt)
    return generate_password_hash(password)

  @staticmethod
  def verify_password(password: str, password_hash: str) -> bool:
    """Verifies a plaintext password against a stored Werkzeug password hash."""
    if not password or not password_hash:
      return False
    return check_password_hash(password_hash, password)

  @staticmethod
  def generate_salt(length: int = 16) -> str:
    """Generates a random salt string using Werkzeug's gen_salt."""
    return gen_salt(max(8, int(length)))

  def _row_to_dict(self, row: Any) -> dict[str, Any] | None:
    if row is None:
      return None
    if isinstance(row, dict):
      return dict(row)
    # Supports tuple/sequence rows in order: (id, email, password_hash, ...)
    if hasattr(row, "__getitem__"):
      return {
          "id": row[0] if len(row) > 0 else None,
          "email": row[1] if len(row) > 1 else None,
          "password_hash": row[2] if len(row) > 2 else None,
      }
    return None

  def get_user_by_email(self, email: str) -> dict[str, Any] | None:
    """Fetches a user record by email, returning a dict or None."""
    normalized = self.normalize_email(email)
    if not normalized:
      return None

    query = (
        f"SELECT id, email, password_hash FROM {self.users_table} "
        "WHERE LOWER(email) = %s LIMIT 1"
    )
    cursor = self.db.execute(query, (normalized,))
    row = cursor.fetchone() if hasattr(cursor, "fetchone") else cursor
    return self._row_to_dict(row)

  def login(self, email: str, password: str) -> dict[str, Any] | None:
    """Authenticates a user by email and password.

    Returns a safe user dict (without password_hash) on success, or None if invalid.
    """
    user = self.get_user_by_email(email)
    if not user or not user.get("password_hash"):
      return None

    if not self.verify_password(password, user["password_hash"]):
      return None

    return {
        "id": user.get("id"),
        "email": user.get("email"),
    }

  def create_user(self, email: str, password: str) -> dict[str, Any]:
    """Creates a new user after checking for duplicates and hashing the password."""
    normalized = self.normalize_email(email)
    if not normalized or "@" not in normalized:
      raise AuthError("A valid email address is required.")

    if self.get_user_by_email(normalized) is not None:
      raise AuthError("A user with this email already exists.")

    hashed_password = self.hash_password(password)
    query = (
        f"INSERT INTO {self.users_table} (email, password_hash) "
        "VALUES (%s, %s)"
    )
    self.db.execute(query, (normalized, hashed_password))
    self.db.commit()

    created = self.get_user_by_email(normalized)
    return {
        "id": created.get("id") if created else None,
        "email": normalized,
    }

  def update_password(self, email: str, new_password: str) -> bool:
    """Updates an existing user's password hash. Returns True if a row was updated."""
    normalized = self.normalize_email(email)
    if not normalized:
      raise AuthError("Email is required.")

    hashed_password = self.hash_password(new_password)
    query = (
        f"UPDATE {self.users_table} SET password_hash = %s "
        "WHERE LOWER(email) = %s"
    )
    cursor = self.db.execute(query, (hashed_password, normalized))
    self.db.commit()

    rowcount = getattr(cursor, "rowcount", None)
    return bool(rowcount and rowcount > 0)

  def delete_user(self, email: str) -> bool:
    """Deletes a user by email. Returns True if a row was deleted."""
    normalized = self.normalize_email(email)
    if not normalized:
      return False

    query = f"DELETE FROM {self.users_table} WHERE LOWER(email) = %s"
    cursor = self.db.execute(query, (normalized,))
    self.db.commit()

    rowcount = getattr(cursor, "rowcount", None)
    return bool(rowcount and rowcount > 0)