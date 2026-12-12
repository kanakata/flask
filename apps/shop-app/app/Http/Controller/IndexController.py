from flask import render_template
from app import ProductModel
class IndexController():
    @staticmethod
    def index() -> str:
        return render_template("user/pages/index.html")
        