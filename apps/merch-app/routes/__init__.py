from flask import Flask, render_template, request, jsonify
from app.Http.Controller.IndexController import IndexController
from app.Http.Controller.ProductController import ProductController
from app.Http.Controller.CheckoutController import CheckoutController
from app.Http.Controller.OrderConfirmationController import OrderConfirmationController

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