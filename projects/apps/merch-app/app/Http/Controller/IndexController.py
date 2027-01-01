from flask import render_template
from app.Model.ProductModel import ProductModel
class IndexController():
    @staticmethod
    def index():
        return render_template("index.html", products=ProductModel().fetch_products())