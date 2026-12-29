from flask import Flask, render_template, request, jsonify
from app.Http.Controller.IndexController import IndexController
from app.Http.Controller.ProductController import ProductController
from app.Http.Controller.CheckoutController import CheckoutController
from app.Http.Controller.OrderConfirmationController import OrderConfirmationController
from app.Model.MpesaModel import MpesaModel
from app.Services.MpesaService import MpesaService

class Router():
    def __init__(self, application_instance=Flask):
        self.app = application_instance or Flask(__name__)
    
    def registerRoutes(self):
        app = self.app
        
        @app.route("/")
        def index():
            return IndexController.index()
        
        @app.route("/cart")
        def cart():
            return render_template("cart.html")
        
        @app.route("/checkout")
        def serve_checkout():
            return render_template("checkout.html")

        @app.post("/checkout")
        def checkout():
            return CheckoutController.index()
        
        @app.route("/product")
        def product_detail():
            return ProductController.index()
        
        @app.route("/order_confirmation")
        def order_confirmation():
            return OrderConfirmationController.index()
        

        def _serialize_payment(payment: MpesaModel | None, checkout_request_id: str) -> dict:
            if payment is None:
                return {
                    "checkout_request_id": checkout_request_id,
                    "status": "PENDING",
                    "receipt": None,
                    "reason": None,
                    "order_number": None,
                }

            return {
                "checkout_request_id": payment.checkout_request_id,
                "status": payment.status,
                "receipt": payment.receipt,
                "reason": None if payment.status == "PAID" else payment.result_desc,
                "order_number": payment.account_reference,
            }

        @app.post("/mpesa/callback")
        def callback():
            payload = request.get_json(silent=True)
            if not isinstance(payload, dict):
                return jsonify({"ResultCode": 1, "ResultDesc": "Invalid JSON payload"}), 400

            try:
                state = MpesaService.record_callback(payload)
            except Exception:
                app.logger.exception("Failed to process M-Pesa callback")
                return jsonify({"ResultCode": 1, "ResultDesc": "Processing error"}), 500

            checkout_id = (
                payload.get("Body", {})
                .get("stkCallback", {})
                .get("CheckoutRequestID")
            )
            payment = (
                MpesaModel.query.filter_by(checkout_request_id=checkout_id).first()
                if checkout_id
                else None
            )

            return jsonify(
                {
                    "ResultCode": 0,
                    "ResultDesc": "Accepted",
                    "payment": _serialize_payment(payment, checkout_id or "") if checkout_id else state,
                }
            ), 200


        @app.get("/api/status/<checkout_request_id>")
        def payment_status(checkout_request_id):
            payment = MpesaModel.query.filter_by(
                checkout_request_id=checkout_request_id
            ).first()

            return jsonify(_serialize_payment(payment, checkout_request_id)), 200
        
        @app.errorhandler(404)
        def not_found_error(error):
            accepts_json = (
                request.path.startswith("/api/")
                or request.accept_mimetypes.best_match(["application/json", "text/html"])
                == "application/json"
            )
            if accepts_json:
                return jsonify(
                    {
                        "error": "not_found",
                        "status": 404,
                        "message": getattr(error, "description", "Resource not found."),
                        "path": request.path,
                    }
                ), 404

            return render_template(
                "errors/404.html",
                error_description=getattr(error, "description", None),
                requested_path=request.full_path.rstrip("?"),
                store_name=app.config.get("STORE_NAME", "Studio Merch"),
            ), 404