# 视图模块
from .auth import auth_bp
from .main import main_bp
from .admin import admin_bp
from .monitor import monitor_bp


def register_blueprints(app):
    """注册蓝图"""
    app.register_blueprint(auth_bp)
    app.register_blueprint(main_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(monitor_bp)
