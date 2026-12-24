from flask import Flask
from pathlib import Path
from routes import StoreRouter
from app import HeadersMiddleware
import os
from dotenv import load_dotenv
load_dotenv()
app = Flask(__name__)

app.config.from_mapping(
    DATABASE=Path(os.path.join(__file__, "database", "shop.sqlite")).resolve(),
    ROOT=Path(__file__).resolve().parent
)
app.config["ROOT"] = os.getcwd()

shop = StoreRouter()
shop.register_routes(app=app)
HeadersMiddleware(app)

if __name__ == "__main__":
    app.run(debug=True)