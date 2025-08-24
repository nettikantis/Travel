import os
from flask import Flask
from dotenv import load_dotenv

from extensions import db


def create_app() -> Flask:
    load_dotenv()

    app = Flask(__name__, instance_relative_config=False)
    app.config.from_object('config.Config')

    # Initialize extensions
    db.init_app(app)

    # Register blueprints and create DB
    with app.app_context():
        from routes.pages import pages_bp  # noqa: F401
        from routes.api import api_bp  # noqa: F401
        from models import Bookmark  # ensure models are registered

        app.register_blueprint(pages_bp)
        app.register_blueprint(api_bp, url_prefix='/api')

        db.create_all()

    return app


if __name__ == '__main__':
    app = create_app()
    app.run(host='0.0.0.0', port=int(os.getenv('PORT', 5000)), debug=True)