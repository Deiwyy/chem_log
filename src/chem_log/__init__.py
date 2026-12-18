import json
import os
from flask import Flask, g

from chem_log.database import db
from chem_log import models


def create_app():
    # create and configure the app
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_mapping(
        APP_VER="1.0.0",
        SECRET_KEY='dev',
        DATABASE=os.path.join(app.instance_path, "chem_log.sqlite"),
    )

    app.jinja_env.filters["from_json"] = json.loads

    # ensure the instance folder exists
    os.makedirs(app.instance_path, exist_ok=True)

    # initialize the database
    db.init(
        app.config["DATABASE"],
        pragmas={"foreign_keys": 1}
    )

    db.connect()

    # if first run, create dbinfo
    if not models.DBInfo.table_exists():
        db.create_tables([models.DBInfo])
        models.DBInfo.create(
            app_version=app.config["APP_VER"]
        )

    # create tables if not exists
    db.create_tables([
        models.Setting,
        models.Client,
        models.Address,
        models.HourEntry
    ], safe=True)

    db.close()

    # connect to db every request, close on teardown
    @app.before_request
    def before_request():
        if db.is_closed():
            db.connect()

    @app.teardown_appcontext
    def teardown_db(exception):
        if not db.is_closed():
            db.close()


    from chem_log.blueprints import settings, clients, addresses, home, hours, trips

    app.register_blueprint(home.bp)
    app.register_blueprint(settings.bp, url_prefix="/settings")
    app.register_blueprint(clients.bp, url_prefix="/clients")
    app.register_blueprint(hours.bp, url_prefix="/hours")
    app.register_blueprint(addresses.bp, url_prefix="/addresses")
    app.register_blueprint(trips.bp, url_prefix="/trips")

    return app