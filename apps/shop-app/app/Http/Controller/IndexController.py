from flask import render_template
class IndexController():
    @staticmethod
    def index() -> str:
        return render_template("user/pages/index.html")
        