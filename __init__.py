"""
PrettyCHS package initializer.
Sets up core extensions, scheduler, and exposes the app factory.
"""

from flask_sqlalchemy import SQLAlchemy
from flask_mail import Mail
from flask_login import LoginManager
from apscheduler.schedulers.background import BackgroundScheduler

# -------------------------------
# 🔧 Core Extensions
# -------------------------------
db = SQLAlchemy()
mail = Mail()
login_manager = LoginManager()
scheduler = BackgroundScheduler()

def init_extensions(app):
    """
    Initialize all Flask extensions with the given app.
    Keeps extension wiring centralized and audit-ready.
    """
    db.init_app(app)
    mail.init_app(app)
    login_manager.init_app(app)

    # -------------------------------
    # ⏰ Scheduler Activation
    # -------------------------------
    if not scheduler.running:
        scheduler.start()

        # Register all jobs from the jobs registry
        from prettychs.jobs import register_jobs
        register_jobs(scheduler)

# -------------------------------
# 📦 Public API
# -------------------------------
from .app_factory import create_app

__all__ = ["create_app", "db", "mail", "login_manager", "scheduler", "init_extensions"]