# app_factory.py
import os
from flask import Flask, render_template
from dotenv import load_dotenv
from prettychs import init_extensions   # centralized extension registry
from prettychs.db import db

def create_app(config_name="development"):
    load_dotenv()
    app = Flask(__name__)

    # -------------------------------
    # 🔧 Load Config by Environment
    # -------------------------------
    from prettychs.config import config_map
    app.config.from_object(config_map[config_name])

    # -------------------------------
    # 🗄️ Initialize Extensions
    # -------------------------------
    init_extensions(app)

    # -------------------------------
    # 🏠 Default Route
    # -------------------------------
    @app.route('/')
    def home():
        return render_template('index-live.html')

    # -------------------------------
    # 🚀 Register Blueprints
    # -------------------------------
    from prettychs.prettychs_app import (
        vendor_bp, client_bp, admin_bp,
        lookup_bp, workorder_bp, document_bp
    )
    app.register_blueprint(vendor_bp)
    app.register_blueprint(client_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(lookup_bp)
    app.register_blueprint(workorder_bp)
    app.register_blueprint(document_bp)

    # -------------------------------
    # 📥 Import Routes (attach to blueprints)
    # -------------------------------
    import prettychs.vendor.routes
    import prettychs.client.routes
    import prettychs.admin.routes
    import prettychs.lookup.routes
    import prettychs.workorder.routes
    import prettychs.document.routes

    return app