from datetime import datetime, timezone
from sqlalchemy import BigInteger, DateTime, Integer, String, create_engine, select
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column

engine = create_engine("sqlite:///nyathi.sqlite", echo=True)

class Base(DeclarativeBase):
    pass

class Products(Base):
    __tablename__ = "products"

    id: Mapped[int] = mapped_column(
        BigInteger().with_variant(Integer, "sqlite"),
        primary_key=True,
        autoincrement=True,
    )
    product_id: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    created_at: Mapped[datetime | None] = mapped_column(
        DateTime, default=lambda: datetime.now(timezone.utc), nullable=True
    )
    updated_at: Mapped[datetime | None] = mapped_column(
        DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=True,
    )
    product_name: Mapped[str] = mapped_column(String(60), nullable=False)
    product_description: Mapped[str] = mapped_column(String(150), nullable=False)
    product_category: Mapped[str] = mapped_column(String(60), nullable=False, index=True)
    product_brand: Mapped[str | None] = mapped_column(String(60), nullable=True)
    product_coupon: Mapped[str | None] = mapped_column(String(60), nullable=True)
    product_tag: Mapped[str | None] = mapped_column(String(60), nullable=True)
    product_color: Mapped[str] = mapped_column(String(60), nullable=False)
    product_price: Mapped[int] = mapped_column(Integer, nullable=False, index=True)
    product_revenue: Mapped[int | None] = mapped_column(Integer, nullable=True)
    product_count: Mapped[int] = mapped_column(Integer, nullable=False)
    product_discount: Mapped[int | None] = mapped_column(Integer, nullable=True)
    product_sizes: Mapped[str | None] = mapped_column(String(60), nullable=True)
    product_rating: Mapped[int | None] = mapped_column(Integer, nullable=True)
    product_image: Mapped[str | None] = mapped_column(String(60), nullable=True)
    product_images: Mapped[str | None] = mapped_column(String(255), nullable=True)
    product_reviews: Mapped[int | None] = mapped_column(Integer, nullable=True)
    product_badge: Mapped[str] = mapped_column(
        String(255), nullable=False, default="available", server_default="available"
    )
    product_meta_title: Mapped[str | None] = mapped_column(String(255), nullable=True)
    product_meta_description: Mapped[str | None] = mapped_column(String(255), nullable=True)

    @classmethod
    def get_product(cls, row_id: int):
        with Session(engine) as session:
            return session.get(cls, row_id)


if __name__ == "__main__":
    print(Products.get_product(1))