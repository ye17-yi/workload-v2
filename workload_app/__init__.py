"""Workload v2 application factory."""

import os

from flask import Flask

from config import Config


def create_app(test_config: dict | None = None) -> Flask:
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_object(Config)
    os.makedirs(app.instance_path, exist_ok=True)
    app.config.from_mapping(
        DATABASE=os.path.join(app.instance_path, "workload_v2.db"),
    )
    if test_config:
        app.config.update(test_config)

    from . import db
    db.init_app(app)

    from .blueprints.catalog import bp as catalog_bp
    from .blueprints.workloads import bp as workloads_bp
    from .blueprints.approvals import bp as approvals_bp
    from .blueprints.stats import bp as stats_bp

    app.register_blueprint(catalog_bp)
    app.register_blueprint(workloads_bp)
    app.register_blueprint(approvals_bp)
    app.register_blueprint(stats_bp)

    with app.app_context():
        db.init_db()

    return app
