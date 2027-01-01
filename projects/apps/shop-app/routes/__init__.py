from collections.abc import Iterable
from flask import Blueprint, Flask, abort, render_template, g, request, redirect
from werkzeug.security import check_password_hash, generate_password_hash
import json
import os
from app import IndexController
from app import ShopController

class Router:
    default_categories: tuple[str, ...] = ("footwear", "clothing", "medical")
    def __init__(
        self,
        store_name: str = "PEGPEM",
        categories: Iterable[str] | None = None,
        featured: Iterable[str] | None = None,
    ) -> None:
        self.store_name = store_name
        self.categories = tuple(categories) if categories is not None else self.default_categories
        self.featured = tuple(featured) if featured is not None else self.categories

    def _base_context(self) -> dict[str, object]:
        return {
            "store_name": self.store_name,
            "categories": self.categories,
        }

    def register_routes(self, app: Flask) -> None:
        bp = Blueprint("user", __name__)
        
        # user
        @app.route("/")
        def index() -> str:
            return IndexController().index()
            
        @app.route("/user/faq")
        def serve_faq():
            return render_template("user/pages/faq.html")
        
        @app.route("/user/wishlist")
        def serve_wishlist():
            return render_template("user/pages/wishlist.html")
            
        @app.route("/user/size-guide")
        def serve_size():
            with open(os.path.join(app.root_path, "storage", "size-guide.json"), mode="r", encoding="utf-8") as f:
                store_data = json.load(f)
            print("store_data:", store_data)
            return render_template("user/pages/size-guide.html", 
                                   womenSizes=store_data["womenSizes"], 
                                   menSizes=store_data["menSizes"], 
                                   measures=store_data["measures"]
                                   )

        @app.route("/user/shipping")
        def serve_shipping():
            return render_template("user/pages/shipping.html")
            
        @app.route("/user/privacy")
        def serve_privacy():
            return render_template("user/pages/privacy.html")
        
        @app.route("/user/about")
        def serve_about():
            return render_template("user/pages/about.html")
            
        @app.route("/user/terms")
        def serve_terms():
            return render_template("user/pages/terms.html")
            
        @app.route("/user/contact")
        def serve_contact():
            return render_template("user/pages/contact.html")
            
        @app.route("/user/careers")
        def serve_careers():
            return render_template("user/pages/careers.html")
            
        @app.route("/user/press")
        def serve_press():
            return render_template("user/pages/press.html")
            
        @app.route("/user/cart")
        def serve_cart():
            return render_template("user/cart/cart.html")
            
        @app.route("/user/checkout")
        def serve_checkout():
            return render_template("user/cart/checkout.html")
            
        @app.route("/user/shop")
        def serve_shop():
            return ShopController().index()
        
        @app.route("/user/login", methods=("POST", "GET"))
        def login():
            if request.method == "GET":
                return render_template("user/auth/login.html")
            else:
                pass 
        
        @app.route("/user/forgot-password", methods=("POST", "GET"))
        def forgot_password():
            if request.method == "GET":
                return render_template("user/auth/forgot-password.html")
            else:
                pass
            
        @app.route("/user/register", methods=("POST", "GET"))
        def register():
            if request.method == "GET":
                return render_template("user/auth/register.html")
            else:
                pass
            
        @app.route("/category/<string:category_name>")
        def category(category_name: str) -> str:
            normalized = category_name.lower()
            if normalized not in self.categories:
                abort(404)

            return render_template(
                "user/pages/category.html",
                **self._base_context(),
                category=normalized,
            )

        @app.errorhandler(404)
        def not_found(error: Exception):
            return (
                render_template(
                    "components/utils/404.html",
                    **self._base_context(),
                ),
                404,
            )
            
        # admin
        @app.route("/admin/login")
        def admin_login():
            return render_template("admin/auth/login.html")
        
        @app.post("/admin/auth/login")
        def admin_auth_login():
            email = request.form['email']
            password = request.form['password']
            return redirect("/admin/dashboard")
        
        @app.route("/admin/dashboard")
        def admin_dashboard():
            return render_template("admin/pages/dashboard.html")

        app.register_blueprint(bp)