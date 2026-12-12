from flask import render_template
from app import ProductModel
from flask import Flask, jsonify, request
from app import ProductsModel, db, get_database_uri
import math
class ShopController:
    @staticmethod
    def index():
        return render_template("user/pages/shop.html")

    PER_PAGE = 9


    def create_app() -> Flask:
        app = Flask(__name__)
        app.config["SQLALCHEMY_DATABASE_URI"] = get_database_uri()
        app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
        db.init_app(app)

        with app.app_context():
            db.create_all()

        return app


    app = create_app()


    def normalize_category(category: str) -> str:
        return category.replace("+", " ")


    def serve_categories_count() -> dict[str, int]:
        categories = ProductsModel.categories()
        return {
            cat_name: ProductsModel.categories_count(cat_name)
            for cat_name in categories
        }


    def avail_products(
        fetcher,
        page: int = 1,
        category: str = "",
        include_category: bool = False,
    ):
        result = fetcher()
        products = [item.to_dict() for item in result["data"]]
        total = int(result["count"])
        current_page = max(1, int(page or 1))

        cumulative_raw = current_page * PER_PAGE
        product_cumulative = total if cumulative_raw > total else cumulative_raw
        total_pages = math.ceil(total / PER_PAGE) if total > 0 else 0

        payload = {
            "products": products,
            "total": total,
            "current_page": current_page,
            "per_page": PER_PAGE,
            "total_pages": total_pages,
            "product_cumulative": product_cumulative,
            "categories": serve_categories_count(),
        }

        if include_category:
            payload["category"] = category

        return jsonify(payload)


    def get_page_param(default: int = 1) -> int:
        raw_page = request.args.get("page", default)
        try:
            return max(1, int(raw_page))
        except (TypeError, ValueError):
            return default


    # -------------------------------------------------------------------------
    # Shop / Availing Data API Endpoints (Mirroring ShopController)
    # -------------------------------------------------------------------------

    @app.get("/api/products")
    def serve_products():
        page = get_page_param(1)
        offset = (PER_PAGE * page) - PER_PAGE
        return avail_products(
            lambda: ProductsModel.fetch_products(per_page=PER_PAGE, offset=offset),
            page=page,
        )


    @app.get("/api/products/batch")
    @app.get("/api/products/batch/<int:page>")
    def serve_requested_batch_of_products(page: int = 1):
        page = get_page_param(page)
        offset = (PER_PAGE * page) - PER_PAGE
        return avail_products(
            lambda: ProductsModel.fetch_products(per_page=PER_PAGE, offset=offset),
            page=page,
            include_category=True,
        )


    @app.get("/api/products/category/<category>")
    def serve_products_filtered_by_category(category: str):
        clean_category = normalize_category(category)
        page = get_page_param(1)
        offset = (PER_PAGE * page) - PER_PAGE
        return avail_products(
            lambda: ProductsModel.fetch_categorized_products(
                category=clean_category, per_page=PER_PAGE, offset=offset
            ),
            page=page,
            category=clean_category,
        )


    @app.get("/api/products/category/<category>/batch")
    @app.get("/api/products/category/<category>/batch/<int:page>")
    def serve_requested_categorized_batch_of_products(category: str, page: int = 1):
        clean_category = normalize_category(category)
        page = get_page_param(page)
        offset = (PER_PAGE * page) - PER_PAGE
        return avail_products(
            lambda: ProductsModel.fetch_categorized_products(
                category=clean_category, per_page=PER_PAGE, offset=offset
            ),
            page=page,
            category=clean_category,
        )


    @app.get("/api/shop/category/<category>")
    @app.get("/api/shop/category/<category>/<int:page>")
    def serve_categorized_products(category: str, page: int = 1):
        clean_category = normalize_category(category)
        page = get_page_param(page)
        offset = (PER_PAGE * page) - PER_PAGE
        return avail_products(
            lambda: ProductsModel.fetch_categorized_products(
                category=clean_category, per_page=PER_PAGE, offset=offset
            ),
            page=page,
            category=clean_category,
            include_category=True,
        )


    @app.get("/api/products/price/<int:price>")
    def serve_products_filtered_by_price(price: int):
        page = get_page_param(1)
        offset = (PER_PAGE * page) - PER_PAGE
        return avail_products(
            lambda: ProductsModel.fetch_product_filtered_by_price(
                price=price, per_page=PER_PAGE, offset=offset
            ),
            page=page,
        )


    @app.get("/api/products/category/<category>/price/<int:price>")
    def serve_products_filtered_by_category_and_price(category: str, price: int):
        clean_category = normalize_category(category)
        page = get_page_param(1)
        offset = (PER_PAGE * page) - PER_PAGE
        return avail_products(
            lambda: ProductsModel.fetch_products_filtered_by_category_and_price(
                category=clean_category, price=price, per_page=PER_PAGE, offset=offset
            ),
            page=page,
            category=clean_category,
        )


    @app.get("/api/products/featured")
    def serve_featured_products():
        items = [p.to_dict() for p in ProductsModel.featured()]
        return jsonify({"products": items, "count": len(items)})


    @app.get("/api/products/<product_code>")
    def serve_single_product(product_code: str):
        matches = [p.to_dict() for p in ProductsModel.fetch_product(product_code)]
        if not matches:
            return jsonify({"error": "Product not found"}), 404
        return jsonify({"products": matches, "product": matches[0]})


    @app.get("/api/products/<product_code>/related")
    def serve_related_products(product_code: str):
        related = [p.to_dict() for p in ProductsModel.fetch_related_products(product_code)]
        return jsonify({"products": related, "count": len(related)})


    # -------------------------------------------------------------------------
    # Basic CRUD API Endpoints
    # -------------------------------------------------------------------------

    @app.post("/api/products")
    def api_create_product():
        payload = request.get_json(silent=True) or {}
        required = [
            "product_id",
            "product_name",
            "product_description",
            "product_category",
            "product_color",
            "product_price",
            "product_count",
        ]
        missing = [field for field in required if field not in payload]
        if missing:
            return jsonify({"error": "Missing required fields", "missing": missing}), 400

        created = ProductsModel.create_product(payload)
        return jsonify({"message": "Product created", "product": created.to_dict()}), 201


    @app.put("/api/products/<product_code>")
    @app.patch("/api/products/<product_code>")
    def api_update_product(product_code: str):
        payload = request.get_json(silent=True) or {}
        updated = ProductsModel.update_product(product_code, payload)
        if not updated:
            return jsonify({"error": "Product not found"}), 404
        return jsonify({"message": "Product updated", "product": updated.to_dict()})


    @app.delete("/api/products/<product_code>")
    def api_delete_product(product_code: str):
        deleted = ProductsModel.delete_product(product_code)
        if not deleted:
            return jsonify({"error": "Product not found"}), 404
        return jsonify({"message": "Product deleted", "product_id": product_code})


    # if __name__ == "__main__":
    #     app.run(debug=True)