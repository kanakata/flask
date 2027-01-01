from flask import render_template, request
from app.Model.ProductModel import ProductModel
class ProductController():
    @staticmethod
    def index():
        return render_template("product.html", product=ProductModel.fetch_product(request.args.get("slug", "")))