from routes import Router
from app.Model.ProductModel import product_db
from app import HeadersMiddleware
from database.seeders.ProductSeeder import seed_command
import os
from pathlib import Path
from flask import Flask
from flask_migrate import Migrate
from dotenv import load_dotenv

load_dotenv()
app = Flask(__name__)
app.secret_key = os.getenv("APP_SECRET_KEY") or "hello world"

# sqlalchemy database and models configuration.
DEFAULT_DB_PATH = os.path.join(Path().resolve(), "database", "nyathi.sqlite")

app.config["SQLALCHEMY_DATABASE_URI"] = f"sqlite:///{DEFAULT_DB_PATH}"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

product_db.init_app(app)
migrate = Migrate(app, product_db)
app.cli.add_command(seed_command)

@app.context_processor
def load_global_template_variables():
    return {
        "store_name": os.getenv("APP_NAME") or "STUDIO",
        "currency": os.getenv("CURRENCY") or "pegpem",
    }

HeadersMiddleware(app)

router = Router(application_instance=app)
router.registerRoutes()