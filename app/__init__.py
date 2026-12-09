import os
from datetime import datetime

from flask import Flask
from flask_cors import CORS

from .config import Config
from .extensions import db, migrate, scheduler


def create_app(debug=None):
    app = Flask(__name__)
    app.config.from_object(Config)
    if debug is not None:
        app.config["DEBUG"] = debug

    CORS(
        app,
        resources={
            r"/*": {
                "origins": [
                    "http://127.0.0.1:5173",
                    "http://localhost:5173",
                    "http://localhost:3000",
                ]
            }
        },
        supports_credentials=True,
    )

    db.init_app(app)
    migrate.init_app(app, db)
    scheduler.init_app(app)

    from .routes import api, get_liveFeed

    app.register_blueprint(api)

    def run_feed_job():
        with app.app_context():
            get_liveFeed()

    scheduler.add_job(
        id="FetchNewsJob",
        func=run_feed_job,
        trigger="interval",
        minutes=15,
        next_run_time=datetime.now(),
        replace_existing=True,
    )
    if not app.debug or os.environ.get("WERKZEUG_RUN_MAIN") == "true":
        if not scheduler.running:
            scheduler.start()

    return app