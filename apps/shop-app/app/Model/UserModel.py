from flask_sqlalchemy import SQLAlchemy
db = SQLAlchemy()
class UserModel(db.Model):
    __tablename__ = "users"
    
    id = db.Column()
    name = ""
    email = ""
    password = ""
    
    