import json
from datetime import datetime
from flask import flash, redirect, request, url_for
from app.Model.ProductModel import ProductModel, product_db
from app.Model.OrderModel import OrderModel, OrderItemModel

class CheckoutController():
    @staticmethod
    def index():
        raw_cart = request.form.get("cart_json", "[]")
        try:
            raw_items = json.loads(raw_cart)
        except (json.JSONDecodeError, TypeError):
            raw_items = []

        if not isinstance(raw_items, list) or not raw_items:
            flash("Your cart is empty.", "error")
            return redirect(url_for("cart"))

        customer_name = request.form.get("customer_name", "").strip()
        email = request.form.get("email", "").strip()
        phone = request.form.get("phone", "").strip()
        address = request.form.get("address", "").strip()
        payment_method = request.form.get("payment_method", "mobile_money").strip()

        if not all([customer_name, email, phone, address]):
            flash("Please complete all required delivery details.", "error")
            return redirect(url_for("checkout"))

        # Re-verify prices from SQLite instead of trusting client-submitted prices
        clean_items = []
        subtotal = 0.0

        for entry in raw_items:
            if not isinstance(entry, dict):
                continue
            qty = max(1, min(99, int(entry.get("qty", 1) or 1)))
            size = str(entry.get("size", "M")).strip()[:16] or "M"
            product_id = entry.get("id")

            product = ProductModel.query.get(product_id) if product_id is not None else None
            if product is None and entry.get("slug"):
                product = ProductModel.query.filter_by(slug=entry["slug"]).first()

            if product is not None:
                unit_price = float(product.price)
                name = product.name
                resolved_id = product.id
            else:
                # Fallback only if catalog lookup is bypassed during early prototyping
                unit_price = max(0.0, float(entry.get("price", 0.0) or 0.0))
                name = str(entry.get("name", "Merch Item")).strip()[:160]
                resolved_id = product_id

            line_total = round(unit_price * qty, 2)
            subtotal = round(subtotal + line_total, 2)
            clean_items.append(
                {
                    "id": resolved_id,
                    "name": name,
                    "size": size,
                    "qty": qty,
                    "price": unit_price,
                    "line_total": line_total,
                }
            )

        if not clean_items:
            flash("Could not process any valid items from your cart.", "error")
            return redirect(url_for("cart"))

        shipping_fee = float(request.form.get("shipping_fee", 5.00) or 5.00)
        total = round(subtotal + shipping_fee, 2)
        status = "Awaiting Payment" if payment_method == "mobile_money" else "Confirmed"

        # Persist to SQLite if you have OrderModel/OrderItemModel; otherwise fallback dict store
        order_id = f"ORD-{datetime.now().strftime('%Y%m%d%H%M%S')}"
        order = OrderModel(
            order_number=f"ORD-{datetime.now().strftime('%Y%m%d%H%M%S')}",
            customer_name=customer_name,
            email=email,
            phone=phone,
            address=address,
            payment_method=payment_method,
            status="Awaiting Payment" if payment_method == "mobile_money" else "Confirmed",
            currency="KES",
            shipping_fee=shipping_fee,
        )
        for item in clean_items:
            order.items.append(
                OrderItemModel(
                    product_id=item["id"],
                    product_name=item["name"],
                    size=item["size"],
                    unit_price=item["price"],
                    qty=item["qty"],
                )
            )
        order.recalculate_totals()
        product_db.session.add(order)
        product_db.session.commit()
        

        return redirect(url_for("order_confirmation", order_id=order_id, clear_cart=1))