from typing import Any

from sqlalchemy.exc import IntegrityError
from werkzeug.security import check_password_hash, generate_password_hash, gen_salt

from app.Model.ProductModel import product_db
from app.Model.UserModel import UserModel


class AuthError(Exception):
    """Raised when an authentication or user-management operation fails."""


class AuthService:
    """Handles user authentication, credential hashing, and CRUD via Flask-SQLAlchemy."""

    def __init__(self, db=product_db, model=UserModel) -> None:
        self.db = db
        self.model = model

    @staticmethod
    def normalize_email(email: str) -> str:
        return (email or "").strip().lower()

    @staticmethod
    def hash_password(password: str, salt: str | None = None) -> str:
        if not password:
            raise ValueError("Password cannot be empty.")
        if salt is not None:
            return generate_password_hash(password, salt=salt)
        return generate_password_hash(password)

    @staticmethod
    def verify_password(password: str, password_hash: str) -> bool:
        if not password or not password_hash:
            return False
        return check_password_hash(password_hash, password)

    @staticmethod
    def generate_salt(length: int = 16) -> str:
        return gen_salt(max(8, int(length)))

    def get_user_by_email(self, email: str) -> UserModel | None:
        normalized = self.normalize_email(email)
        if not normalized:
            return None
        return self.model.query.filter(
            self.db.func.lower(self.model.email) == normalized
        ).first()

    def login(self, email: str, password: str) -> dict[str, Any] | None:
        user = self.get_user_by_email(email)
        if not user or not user.is_active:
            return None
        if not self.verify_password(password, user.password_hash):
            return None
        return user.to_safe_dict()

    def create_user(self, email: str, password: str, role: str = "customer") -> dict[str, Any]:
        normalized = self.normalize_email(email)
        if not normalized or "@" not in normalized:
            raise AuthError("A valid email address is required.")
        if not password or len(password) < 8:
            raise AuthError("Password must be at least 8 characters.")
        if self.get_user_by_email(normalized) is not None:
            raise AuthError("A user with this email already exists.")

        user = self.model(
            email=normalized,
            password_hash=self.hash_password(password),
            role=role,
            is_active=True,
        )
        self.db.session.add(user)
        try:
            self.db.session.commit()
        except IntegrityError as exc:
            self.db.session.rollback()
            raise AuthError("A user with this email already exists.") from exc

        return user.to_safe_dict()

    def update_password(self, email: str, new_password: str) -> bool:
        user = self.get_user_by_email(email)
        if not user:
            return False
        try:
            user.password_hash = self.hash_password(new_password)
        except ValueError as exc:
            raise AuthError(str(exc)) from exc
        self.db.session.commit()
        return True

    def delete_user(self, email: str) -> bool:
        user = self.get_user_by_email(email)
        if not user:
            return False
        self.db.session.delete(user)
        self.db.session.commit()
        return True