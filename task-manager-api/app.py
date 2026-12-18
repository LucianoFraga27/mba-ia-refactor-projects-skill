import logging

from flask import Flask
from flask_cors import CORS

from config.settings import Settings
from database import db
from middlewares import error_handler
from routes.auth_routes import auth_bp
from routes.category_routes import category_bp
from routes.report_routes import report_bp
from routes.system_routes import system_bp
from routes.task_routes import task_bp
from routes.user_routes import user_bp


def create_app():
    logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(name)s: %(message)s')

    app = Flask(__name__)
    app.config.from_object(Settings)

    CORS(app, origins=Settings.CORS_ORIGINS)
    db.init_app(app)
    error_handler.register(app)

    for blueprint in (system_bp, auth_bp, task_bp, user_bp, category_bp, report_bp):
        app.register_blueprint(blueprint)

    with app.app_context():
        db.create_all()

    return app


app = create_app()

if __name__ == '__main__':
    app.run(host=Settings.HOST, port=Settings.PORT, debug=Settings.DEBUG)
