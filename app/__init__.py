from flask import Flask
from flask_cors import CORS

from .config import Config
from .extensions import db, migrate


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

# initialize app with extensions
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

    from .routes import api

    app.register_blueprint(api)
    return app