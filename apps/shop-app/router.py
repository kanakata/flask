from flask import Flask, render_template, request, url_for


class Router:
    def __init__(self, store_name: str = "PEGPEM"):
        self.store_name = store_name
        self.categories = ["footwear", "clothing", "medical"]
        self.featured = ["footwear", "clothing", "medical"]

    def register_routes(self, app: Flask) -> None:
        @app.route("/")
        def index():
            return render_template(
                "user/pages/index.html",
                storename=self.store_name,
                categories=self.categories,
                featured=self.featured,
            )

        @app.route("/category/<category_name>")
        def category(category_name: str):
            if category_name not in self.categories:
                return render_template("user/pages/404.html", storename=self.store_name), 404
            return render_template(
                "user/pages/category.html",
                storename=self.store_name,
                category=category_name,
                categories=self.categories,
            )