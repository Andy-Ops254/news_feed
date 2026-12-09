import os

class Config:
    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL", "sqlite:///news.db")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    DEBUG = os.getenv("FLASK_DEBUG", "").lower() in {"1", "true"}
    FEED_URLS = [
        "https://standardmedia.co.ke",
        "https://kenyans.co.ke",
        "https://nairobileo.co.ke",
        "https://kbc.co.ke",
    ]