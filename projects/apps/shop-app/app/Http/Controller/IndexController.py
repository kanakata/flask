from flask import render_template, jsonify
from app.Model import ProductsModel
class IndexController():
    @staticmethod
    def index() -> str:
        rows = ProductsModel.featured()
        featured_data = [p.to_dict() for p in rows]
        return render_template(
            "user/pages/index.html", 
            categories = ProductsModel.categories(),
            featured=rows, 
            products=rows, 
            featured_json=featured_data)
        