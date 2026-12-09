import logging
from datetime import datetime
from html.parser import HTMLParser

import feedparser
import requests
from flask import Blueprint, current_app, jsonify, request

from .extensions import db
from .models import Article

logger = logging.getLogger(__name__)
api = Blueprint("api", __name__)


class _TextExtractor(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts = []

    def handle_data(self, data):
        self.parts.append(data)


def _plain_text(value):
    parser = _TextExtractor()
    parser.feed(value)
    return " ".join(" ".join(parser.parts).split())[:250]


def get_liveFeed():
    for url in current_app.config["FEED_URLS"]:
        try:
            response = requests.get(
                url,
                timeout=10,
                headers={
                    "User-Agent": "Mozilla/5.0 (compatible; KenyaNewsApp/1.0)"
                },
            )
            response.raise_for_status()
            feed = feedparser.parse(response.content)

            feed_status = feed.get("status")
            if feed_status is not None and not 200 <= feed_status < 300:
                logger.warning("Feed returned status %s: %s", feed_status, url)
                continue
            if feed.bozo:
                logger.warning(
                    "Feed parsing issue for %s: %s", url, feed.bozo_exception
                )

            source_name = feed.feed.get("title", "Kenyan news")

            for entry in feed.entries[:15]:
                link = entry.get("link")
                if not link or Article.query.filter_by(link=link).first():
                    continue

                published = entry.get("published_parsed")
                article = Article(
                    source=source_name,
                    title=entry.get("title") or "No title",
                    link=link,
                    summary=_plain_text(entry.get("summary") or ""),
                    published_at=datetime(*published[:6]) if published else None,
                )
                db.session.add(article)
                db.session.commit()

        except Exception:
            logger.exception("Error fetching feed %s", url)
            db.session.rollback()


@api.route("/feed", methods=["GET"])
def get_feeds():
    page = max(request.args.get("page", 1, type=int) or 1, 1)
    requested_limit = request.args.get("limit", 20, type=int)
    limit = min(max(requested_limit if requested_limit is not None else 20, 1), 50)

    feeds = (
        Article.query.order_by(
            Article.published_at.desc().nullslast(),
            Article.created_at.desc(),
        )
        .offset((page - 1) * limit)
        .limit(limit)
        .all()
    )
    return jsonify(
        [
            {
                "id": article.id,
                "source": article.source,
                "link": article.link,
                "summary": article.summary,
                "title": article.title,
                "published_at": article.published_at,
            }
            for article in feeds
        ]
    )