from flask import Flask, current_app
from pathlib import Path
from routes import Router
from app import HeadersMiddleware
from app.Model import db
import os
from dotenv import load_dotenv
load_dotenv()
app = Flask(__name__)

app.config.from_mapping(
    ROOT=Path(__file__).resolve().parent
)

# sqlalchemy database and models configuration.
DEFAULT_DB_PATH = os.path.join(Path().resolve(), "database", "nyathi.sqlite")
app.config["SQLALCHEMY_DATABASE_URI"] = f"sqlite:///{DEFAULT_DB_PATH}"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
db.init_app(app)

# global variables accessible by templates.
@app.context_processor
def inject_current_app():
    return {
        "current_app": current_app,
        "app_name": os.getenv("APP_NAME") or "pegpem",
        "promo": "hello world",
        }

# router
router = Router()
router.register_routes(app=app)


# middleware
HeadersMiddleware(app)

if __name__ == "__main__":
    app.run(debug=True)