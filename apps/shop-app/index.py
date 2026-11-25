from flask import Flask
from router import Router
app = Flask(__name__)
shop = Router()
shop.register_routes(app=app)