from flask import request, abort, render_template
from app.Model.OrderModel import OrderModel
class OrderConfirmationController():
    def index():
        order_number = (
                request.args.get("order_id")
                or request.args.get("order_number")
                or ""
            ).strip()

        if not order_number:
            abort(400, description="Missing order reference.")

        order = OrderModel.fetch_by_number(order_number)
        if order is None:   
            abort(404)

        order_data = order.to_dict()
        assert isinstance(order_data.get("items"), list), f"Bad order_data: {order_data!r}"

        return render_template(
            "order_confirmation.html",
            order=order_data,
            currency=order.currency,
            shipping_fee=order.shipping_fee,
        )