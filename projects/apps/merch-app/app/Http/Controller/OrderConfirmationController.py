from flask import request, abort, render_template, flash, current_app
from app.Model.OrderModel import OrderModel
from app.Services.MpesaService import MpesaService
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

        try:
            mpesa = MpesaService()
            result = mpesa.pay(
                phone_number=order_data["phone"],
                amount=order_data["total"],
                account_reference=order_data["id"],  # or order.order_number
                order=order,
            )
        except Exception:
            current_app.logger.exception("STK Push failed for order %s", order_data.get("id"))
            flash("STK Push failed. Please try again.")
            return (
                render_template(
                    "payment.html",
                    order=order_data,
                    currency=order.currency,
                    shipping_fee=order.shipping_fee,
                    checkout_request_id="",
                    payment_error="Unable to initiate M-Pesa prompt.",
                ),
                502,
            )

        res = result.get("res") or {}
        checkout_request_id = res.get("CheckoutRequestID") or ""
        payment_error = None
        status_code = 200

        if result.get("status") != 1:
            payment_error = (
                res.get("ResponseDescription")
                or res.get("errorMessage")
                or "M-Pesa request was not accepted."
            )
            flash(payment_error)
            status_code = 400

        return (
            render_template(
                "payment.html",
                order=order_data,
                currency=order.currency,
                shipping_fee=order.shipping_fee,
                checkout_request_id=checkout_request_id,
                payment_error=payment_error,
            ),
            status_code,
        )
        
        # return render_template(
        #     "payment.html",
        #     order=order_data,
        #     currency=order.currency,
        #     shipping_fee=order.shipping_fee,
        # )