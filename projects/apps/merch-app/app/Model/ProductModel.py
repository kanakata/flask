from flask_sqlalchemy import SQLAlchemy
product_db = SQLAlchemy()
class ProductModel(product_db.Model):
    __tablename__ = "products"
    id = product_db.Column(product_db.Integer, primary_key=True)
    slug = product_db.Column(product_db.String(120), unique=True, nullable=False)
    name = product_db.Column(product_db.String(160), nullable=False)
    category = product_db.Column(product_db.String(60), nullable=False)
    price = product_db.Column(product_db.Float, nullable=False)
    description = product_db.Column(product_db.Text, default="")
    image_url = product_db.Column(product_db.String(255), default="")
    
    @classmethod
    def fetch_products(cls):
        return cls.query.order_by(cls.name.asc()).all()
    
    @classmethod
    def fetch_product(cls, slug):
        return cls.query.filter_by(slug=slug).first_or_404()