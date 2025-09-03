"""
Flask扩展实例
"""
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager
from flask_migrate import Migrate

# 创建扩展实例
db = SQLAlchemy()
jwt = JWTManager()
migrate = Migrate()
