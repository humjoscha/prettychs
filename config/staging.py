from .base import BaseConfig

class StagingConfig(BaseConfig):
    DEBUG = False
    TESTING = True
    SQLALCHEMY_DATABASE_URI = "mysql+pymysql://stage_user:stage_pass@staging-server/prettychs_stage"