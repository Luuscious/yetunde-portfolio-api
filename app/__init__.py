import os
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from dotenv import load_dotenv
from flask_mail import Mail
from flask_cors import CORS
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

load_dotenv()

db = SQLAlchemy()
mail = Mail()
limiter = Limiter(
    key_func=get_remote_address,
    default_limits=[],
)


def create_app():
    app = Flask(__name__)
    required_settings = [
        "DATABASE_URL",
        "MAIL_USERNAME",
        "MAIL_PASSWORD",
        "MAIL_RECIPIENT",
        "FRONTEND_URL",
    ]

    missing_settings = [
        setting for setting in required_settings if not os.getenv(setting)
    ]

    if missing_settings:
        raise RuntimeError(
            f"Missing required environment variables: {', '.join(missing_settings)}"
        )

    CORS(app, resources={r"/*": {"origins": os.getenv("FRONTEND_URL")}})

    app.config["MAIL_SERVER"] = "smtp.gmail.com"
    app.config["MAIL_PORT"] = 465
    app.config["MAIL_USE_TLS"] = False
    app.config["MAIL_USE_SSL"] = True
    app.config["MAIL_USERNAME"] = os.getenv("MAIL_USERNAME")
    app.config["MAIL_PASSWORD"] = os.getenv("MAIL_PASSWORD")
    app.config["MAIL_DEFAULT_SENDER"] = os.getenv("MAIL_USERNAME")
    app.config["MAIL_RECIPIENT"] = os.getenv("MAIL_RECIPIENT")

    app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv("DATABASE_URL")
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    from app.models import Enquiry

    db.init_app(app)
    mail.init_app(app)
    limiter.init_app(app)

    from app.routes import main

    app.register_blueprint(main)

    return app
