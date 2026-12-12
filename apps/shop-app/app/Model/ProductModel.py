import os
from datetime import datetime, timezone
from pathlib import Path
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import func

db = SQLAlchemy()

BASE_DIR = Path(__file__).resolve().parent.parent
DEFAULT_DB_PATH = BASE_DIR / "database" / "app.db"


def get_database_uri() -> str:
    env_uri = os.getenv("DATABASE_URL")
    if env_uri:
        return env_uri
    DEFAULT_DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    return f"sqlite:///{DEFAULT_DB_PATH.as_posix()}"


class ProductsModel(db.Model):
    __tablename__ = "products"

    id = db.Column(db.BigInteger().with_variant(db.Integer, "sqlite"), primary_key=True, autoincrement=True)
    product_id = db.Column(db.String(255), nullable=False, index=True)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=True)
    updated_at = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=True,
    )
    product_name = db.Column(db.String(60), nullable=False)
    product_description = db.Column(db.String(150), nullable=False)
    product_category = db.Column(db.String(60), nullable=False, index=True)
    product_brand = db.Column(db.String(60), nullable=True)
    product_coupon = db.Column(db.String(60), nullable=True)
    product_tag = db.Column(db.String(60), nullable=True)
    product_color = db.Column(db.String(60), nullable=False)
    product_price = db.Column(db.Integer, nullable=False, index=True)
    product_revenue = db.Column(db.Integer, nullable=True)
    product_count = db.Column(db.Integer, nullable=False)
    product_discount = db.Column(db.Integer, nullable=True)
    product_sizes = db.Column(db.String(60), nullable=True)
    product_rating = db.Column(db.Integer, nullable=True)
    product_image = db.Column(db.String(60), nullable=True)
    product_images = db.Column(db.String(255), nullable=True)
    product_reviews = db.Column(db.Integer, nullable=True)
    product_badge = db.Column(db.String(255), nullable=False, default="available", server_default="available")
    product_meta_title = db.Column(db.String(255), nullable=True)
    product_meta_description = db.Column(db.String(255), nullable=True)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "product_id": self.product_id,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
            "product_name": self.product_name,
            "product_description": self.product_description,
            "product_category": self.product_category,
            "product_brand": self.product_brand,
            "product_coupon": self.product_coupon,
            "product_tag": self.product_tag,
            "product_color": self.product_color,
            "product_price": self.product_price,
            "product_revenue": self.product_revenue,
            "product_count": self.product_count,
            "product_discount": self.product_discount,
            "product_sizes": self.product_sizes,
            "product_rating": self.product_rating,
            "product_image": self.product_image,
            "product_images": self.product_images,
            "product_reviews": self.product_reviews,
            "product_badge": self.product_badge,
            "product_meta_title": self.product_meta_title,
            "product_meta_description": self.product_meta_description,
        }

    # -------------------------------------------------------------------------
    # Basic CRUD Operations
    # -------------------------------------------------------------------------

    @classmethod
    def create_product(cls, data: dict) -> "ProductsModel":
        allowed_fields = {col.name for col in cls.__table__.columns if col.name != "id"}
        clean_data = {k: v for k, v in data.items() if k in allowed_fields}
        product = cls(**clean_data)
        db.session.add(product)
        db.session.commit()
        return product

    @classmethod
    def get_by_id(cls, row_id: int) -> "ProductsModel | None":
        return db.session.get(cls, row_id)

    @classmethod
    def update_product(cls, product_code: int | str, data: dict) -> "ProductsModel | None":
        product = cls.query.filter(cls.product_id == str(product_code)).first()
        if not product:
            return None

        protected = {"id", "created_at"}
        allowed_fields = {col.name for col in cls.__table__.columns if col.name not in protected}
        for key, value in data.items():
            if key in allowed_fields:
                setattr(product, key, value)

        product.updated_at = datetime.now(timezone.utc)
        db.session.commit()
        return product

    @classmethod
    def delete_product(cls, product_code: int | str) -> bool:
        product = cls.query.filter(cls.product_id == str(product_code)).first()
        if not product:
            return False
        db.session.delete(product)
        db.session.commit()
        return True

    # -------------------------------------------------------------------------
    # Laravel ProductsModel Query Methods
    # -------------------------------------------------------------------------

    @classmethod
    def featured(cls) -> list["ProductsModel"]:
        return cls.query.filter(cls.product_rating > 4).limit(4).all()

    @classmethod
    def categories(cls, default: str = "landing") -> list[str]:
        query = db.session.query(cls.product_category).distinct()
        if default == "landing":
            query = query.limit(4)
        return [row[0] for row in query.all() if row[0] is not None]

    @classmethod
    def product_count(cls) -> int:
        return db.session.query(func.count(cls.id)).scalar() or 0

    @classmethod
    def categories_count(cls, category: str) -> int:
        return (
            db.session.query(func.count(cls.id))
            .filter(cls.product_category == category)
            .scalar()
            or 0
        )

    @classmethod
    def fetch_product(cls, product_code: int | str) -> list["ProductsModel"]:
        return cls.query.filter(cls.product_id == str(product_code)).all()

    @classmethod
    def fetch_related_products(cls, product_code: int | str) -> list["ProductsModel"]:
        target = cls.query.filter(cls.product_id == str(product_code)).first()
        if not target:
            return []
        return (
            cls.query.filter(cls.product_category == target.product_category)
            .limit(4)
            .all()
        )

    @classmethod
    def fetch_product_filtered_by_price(cls, price: int, per_page: int, offset: int) -> dict:
        base_filter = cls.product_price <= price
        data = cls.query.filter(base_filter).limit(per_page).offset(offset).all()
        count = db.session.query(func.count(cls.id)).filter(base_filter).scalar() or 0
        return {"data": data, "count": count}

    @classmethod
    def fetch_products_filtered_by_category_and_price(
        cls, category: str, price: int, per_page: int, offset: int
    ) -> dict:
        filters = [cls.product_price <= price, cls.product_category == category]
        data = cls.query.filter(*filters).limit(per_page).offset(offset).all()
        count = db.session.query(func.count(cls.id)).filter(*filters).scalar() or 0
        return {"data": data, "count": count}

    @classmethod
    def fetch_products(cls, per_page: int, offset: int) -> dict:
        data = cls.query.limit(per_page).offset(offset).all()
        count = db.session.query(func.count(cls.id)).scalar() or 0
        return {"data": data, "count": count}

    @classmethod
    def fetch_categorized_products(cls, category: str, per_page: int, offset: int) -> dict:
        base_filter = cls.product_category == category
        data = cls.query.filter(base_filter).limit(per_page).offset(offset).all()
        count = db.session.query(func.count(cls.id)).filter(base_filter).scalar() or 0
        return {"data": data, "count": count}

    @classmethod
    def save_product(cls, data: dict) -> bool:
        try:
            cls.create_product(data)
            return True
        except Exception:
            db.session.rollback()
            raise