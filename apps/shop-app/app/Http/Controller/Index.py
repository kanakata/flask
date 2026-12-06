from flask import Flask, render_template
from app import ProductsRepository, ShopController
class IndexController():
    
    def __init__(self):
        self.app = Flask(__name__)
        
    @staticmethod
    def index() -> str:
        return render_template("user/pages/index.html")
        