import logging

from flask import Flask
from flask_cors import CORS

from src import database
from src.config.settings import Settings
from src.middlewares import error_handler
from src.views import pedido_routes, produto_routes, sistema_routes, usuario_routes


def create_app():
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")

    app = Flask(__name__)
    app.config.from_object(Settings)

    if Settings.CORS_ORIGINS:
        CORS(app, origins=Settings.CORS_ORIGINS)

    database.init_app(app)
    error_handler.register(app)

    for module in (produto_routes, usuario_routes, pedido_routes, sistema_routes):
        app.register_blueprint(module.bp)

    return app
