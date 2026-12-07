from .extensions import db

class Article(db.Model):
    __tablename__ = "articles"

    id = db.Column(db.Integer, primary_key=True)
    source = db.Column(db.String(300))
    title = db.Column(db.String(100), nullable=False)
    summary = db.Column(db.Text)
    link = db.Column (db.String, unique=True, nullable=False )
    published_at = db.Column(db.DateTime, server_default=db.func.now())
    created_at = db.Column(db.DateTime, server_default=db.func.now())