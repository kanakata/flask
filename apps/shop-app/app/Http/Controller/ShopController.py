from flask import render_template
class ShopController:
    @staticmethod
    def index():
        return render_template("user/pages/shop.html")