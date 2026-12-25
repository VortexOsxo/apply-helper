import atexit
from dotenv import load_dotenv
from flask import Flask
import os

from src.database import create_db_pool, close_db_pool

from .blueprints import register_blueprints
from .middlewares import JSONProvider


def create_app(env="dev"):
    app = Flask(__name__)

    load_dotenv(dotenv_path=f"config/.env.{env}")

    app.config.from_mapping(
        SECRET_KEY=os.environ.get("SECRET_KEY"),
        DATABASE_URL=os.environ.get("DATABASE_URL"),
    )

    app.json = JSONProvider(app)

    register_blueprints(app)

    create_db_pool(uri=app.config["DATABASE_URL"])
    atexit.register(close_db_pool)

    return app
