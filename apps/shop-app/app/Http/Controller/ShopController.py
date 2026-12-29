from flask import render_template, request, Flask
from app.Model import ProductsModel
class ShopController:
    @staticmethod
    def index():
        page = max(request.args.get("page", 1, type=int), 1)
        per_page = 9
        category = request.args.get("category", type=str)
        max_price = request.args.get("max_price", type=int)
        offset = (page - 1) * per_page

        if category and max_price is not None:
            result = ProductsModel.fetch_products_filtered_by_category_and_price(
                category=category,
                price=max_price,
                per_page=per_page,
                offset=offset,
            )
        elif category:
            result = ProductsModel.fetch_categorized_products(
                category=category,
                per_page=per_page,
                offset=offset,
            )
        elif max_price is not None:
            result = ProductsModel.fetch_product_filtered_by_price(
                price=max_price,
                per_page=per_page,
                offset=offset,
            )
        else:
            result = ProductsModel.fetch_products(per_page=per_page, offset=offset)

        total = result["count"]
        total_pages = max((total + per_page - 1) // per_page, 1)

        return render_template(
            "user/pages/shop.html",
            products=result["data"],
            total=total,
            page=page,
            per_page=per_page,
            total_pages=total_pages,
            selected_category=category,
            max_price=max_price,
            categories=ProductsModel.categories(default="all"),
            featured_products=ProductsModel.featured(),
        )

    @staticmethod
    def show(product_code: str):
        matches = ProductsModel.fetch_product(product_code)
        if not matches:
            return render_template("user/pages/404.html"), 404

        product = matches[0]
        related = [
            item
            for item in ProductsModel.fetch_related_products(product_code)
            if item.id != product.id
        ]

        return render_template(
            "user/pages/product_detail.html",
            product=product,
            related_products=related,
        )