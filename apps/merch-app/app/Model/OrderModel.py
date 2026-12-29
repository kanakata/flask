from datetime import datetime, timezone
from flask_sqlalchemy import SQLAlchemy
from app.Model.ProductModel import product_db

class OrderModel(product_db.Model):
    __tablename__ = "orders"

    id = product_db.Column(product_db.Integer, primary_key=True)
    order_number = product_db.Column(product_db.String(32), unique=True, nullable=False, index=True)

    # Customer & delivery snapshot
    customer_name = product_db.Column(product_db.String(160), nullable=False)
    email = product_db.Column(product_db.String(160), nullable=False, index=True)
    phone = product_db.Column(product_db.String(40), nullable=False)
    address = product_db.Column(product_db.Text, nullable=False)

    # Payment & fulfillment state
    payment_method = product_db.Column(product_db.String(40), nullable=False, default="mobile_money")
    status = product_db.Column(product_db.String(40), nullable=False, default="Awaiting Payment", index=True)
    payment_reference = product_db.Column(product_db.String(120), nullable=True)

    # Monetary totals (stored as Float to match ProductModel.price; switch to Numeric for strict ledgering)
    currency = product_db.Column(product_db.String(8), nullable=False, default="KES")
    subtotal = product_db.Column(product_db.Float, nullable=False, default=0.0)
    shipping_fee = product_db.Column(product_db.Float, nullable=False, default=0.0)
    total = product_db.Column(product_db.Float, nullable=False, default=0.0)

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

    items = product_db.relationship(
        "OrderItemModel",
        back_populates="order",
        cascade="all, delete-orphan",
        lazy="joined",
    )

    @classmethod
    def fetch_by_number(cls, order_number: str):
        return cls.query.filter_by(order_number=order_number).first()

    def recalculate_totals(self, shipping_fee: float | None = None):
        if shipping_fee is not None:
            self.shipping_fee = round(float(shipping_fee), 2)
        self.subtotal = round(sum(item.line_total for item in self.items), 2)
        self.total = round(self.subtotal + float(self.shipping_fee or 0.0), 2)

    def to_dict(self) -> dict:
        return {
            "id": self.order_number,
            "db_id": self.id,
            "customer_name": self.customer_name,
            "email": self.email,
            "phone": self.phone,
            "address": self.address,
            "payment_method": self.payment_method,
            "status": self.status,
            "payment_reference": self.payment_reference,
            "currency": self.currency,
            "subtotal": self.subtotal,
            "shipping_fee": self.shipping_fee,
            "total": self.total,
            "created_at": self.created_at.strftime("%Y-%m-%d %H:%M"),
            "items": [item.to_dict() for item in self.items],
        }

class OrderItemModel(product_db.Model):
    __tablename__ = "order_items"

    id = product_db.Column(product_db.Integer, primary_key=True)
    order_id = product_db.Column(
        product_db.Integer,
        product_db.ForeignKey("orders.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    product_id = product_db.Column(
        product_db.Integer,
        product_db.ForeignKey("products.id", ondelete="SET NULL"),
        nullable=True,
    )

    # Snapshot fields so historical receipts don't break if catalog items change or are deleted
    product_name = product_db.Column(product_db.String(160), nullable=False)
    size = product_db.Column(product_db.String(16), nullable=False, default="M")
    unit_price = product_db.Column(product_db.Float, nullable=False)
    qty = product_db.Column(product_db.Integer, nullable=False, default=1)

    order = product_db.relationship("OrderModel", back_populates="items")
    product = product_db.relationship("ProductModel")

    @property
    def line_total(self) -> float:
        return round(float(self.unit_price) * int(self.qty), 2)

    def to_dict(self) -> dict:
        return {
            "id": self.product_id,
            "name": self.product_name,
            "size": self.size,
            "price": self.unit_price,
            "qty": self.qty,
            "line_total": self.line_total,
        }