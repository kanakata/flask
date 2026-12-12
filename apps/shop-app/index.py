from flask import Flask
from routes import StoreRouter
from app import HeadersMiddleware
import os
from dotenv import load_dotenv
load_dotenv()
app = Flask(__name__)
app.config["ROOT"] = os.getcwd()

shop = StoreRouter()
shop.register_routes(app=app)
HeadersMiddleware(app)

if __name__ == "__main__":
    app.run(debug=True)