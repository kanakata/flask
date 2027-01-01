import os
from flask import Flask

def create_app(test_config=None):
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_mapping(
        SECRET_KEY='dev',
        DATABASE=os.path.join(app.instance_path, 'flaskr.sqlite')
    ) # sets some default configuration that the app will use.
    
    if test_config is None:
        app.config.from_pyfile('config.py', silent=True) # overrides the default configuration with values taken from the config.py file in the instance folder if it exists.
    else:
        app.config.from_mapping(test_config)
        
    os.makedirs(app.instance_path, exist_ok=True)
    
    @app.route("/")
    def index():
        return "index"
    
    from . import db
    db.init_app(app)
    
    return app