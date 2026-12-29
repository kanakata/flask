from datetime import datetime, timezone
from app.Model.ProductModel import product_db
class MpesaPaymentModel(product_db.Model):
    __tablename__ = "mpesa_payments"

    id = product_db.Column(product_db.Integer, primary_key=True)
    order_id = product_db.Column(
        product_db.Integer,
        product_db.ForeignKey("orders.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )

    account_reference = product_db.Column(product_db.String(32), nullable=False, index=True)
    merchant_request_id = product_db.Column(product_db.String(64), nullable=True, index=True)
    checkout_request_id = product_db.Column(product_db.String(64), unique=True, nullable=True, index=True)

    phone = product_db.Column(product_db.String(20), nullable=False)
    amount = product_db.Column(product_db.Float, nullable=False, default=0.0)
    status = product_db.Column(product_db.String(32), nullable=False, default="PENDING", index=True)

    receipt = product_db.Column(product_db.String(64), nullable=True, index=True)
    result_code = product_db.Column(product_db.Integer, nullable=True)
    result_desc = product_db.Column(product_db.String(255), nullable=True)
    tx_date = product_db.Column(product_db.String(32), nullable=True)
    payload_json = product_db.Column(product_db.Text, nullable=True)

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

    order = product_db.relationship("OrderModel", backref=product_db.backref("mpesa_payments", lazy="dynamic"))