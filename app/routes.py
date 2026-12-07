from flask import Blueprint
import feedparser

from .models import Article

api = Blueprint('api', __name__,url_prefix='/api')


FEED_URLS= [
    "https://standardmedia.co.ke",
    "https://kenyans.co.ke",
    "https://nairobileo.co.ke",
    "https://kbc.co.ke"
]

def get_liveFeed():
    for url in FEED_URLS:
        try:
            # Pass a User-Agent so Kenyan news firewalls don't block the request
            feed=feedparser.parse(url, agent="Mozilla/5.0 (compatible; KenyaNewsApp/1.0)")
            source_name= feed.feed.get("title", "kenyan news")
        except:
            # coming soon: