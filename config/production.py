from .base import BaseConfig

class ProductionConfig(BaseConfig):
    DEBUG = False
    SQLALCHEMY_DATABASE_URI = "mysql+pymysql://prod_user:prod_pass@prod-server/prettychs"
    SESSION_COOKIE_SECURE = True
    REMEMBER_COOKIE_SECURE = True