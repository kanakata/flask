from datetime import datetime, timezone
from flask_login import UserMixin
from werkzeug.security import check_password_hash, generate_password_hash

from app.Model.ProductModel import product_db


class UserModel(UserMixin, product_db.Model):
    __tablename__ = "users"

    id = product_db.Column(product_db.Integer, primary_key=True)
    email = product_db.Column(product_db.String(160), unique=True, nullable=False, index=True)
    password_hash = product_db.Column(product_db.String(255), nullable=False)
    role = product_db.Column(product_db.String(32), nullable=False, default="customer")
    is_active = product_db.Column(product_db.Boolean, nullable=False, default=True)

    created_at = product_db.Column(
        product_db.DateTime,
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )
    updated_at = product_db.Column(
        product_db.DateTime,
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    def set_password(self, password: str) -> None:
        if not password or len(password) < 8:
            raise ValueError("Password must be at least 8 characters.")
        self.password_hash = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        if not password or not self.password_hash:
            return False
        return check_password_hash(self.password_hash, password)

    def to_safe_dict(self) -> dict:
        return {
            "id": self.id,
            "email": self.email,
            "role": self.role,
            "is_active": self.is_active,
        }