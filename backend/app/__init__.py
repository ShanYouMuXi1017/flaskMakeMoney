import os
from flask import Flask
from flask_cors import CORS

# 从extensions模块导入扩展实例
from app.extensions import db, jwt, migrate


def create_app(config_name=None):
    """应用工厂函数"""
    app = Flask(__name__)
    
    # 加载配置
    if config_name is None:
        config_name = os.environ.get('FLASK_ENV', 'development')
    
    from config import config
    app.config.from_object(config[config_name])
    config[config_name].init_app(app)
    
    # 初始化扩展
    db.init_app(app)
    jwt.init_app(app)
    migrate.init_app(app, db)
    
    # CORS配置
    CORS(app, resources={r"/*": {"origins": app.config['CORS_ORIGINS']}}, supports_credentials=True)
    
    # 注册蓝图
    from app.views import register_blueprints
    register_blueprints(app)
    
    # 错误处理
    register_error_handlers(app)
    
    # JWT错误处理
    register_jwt_handlers(app)
    
    # 创建数据库表
    with app.app_context():
        # 导入模型以确保它们被注册
        from app.models import User
        
        # 创建所有表
        db.create_all()
        
        # 创建默认管理员用户
        admin = User.query.filter_by(username='admin').first()
        if not admin:
            admin = User(
                username='admin',
                email='admin@example.com',
                password='admin123'
            )
            admin.is_admin = True
            db.session.add(admin)
            db.session.commit()
            print("默认管理员用户已创建：admin/admin123")
    
    # 启动性能监控
    try:
        from app.views.monitor import start_performance_monitoring
        start_performance_monitoring()
    except ImportError:
        print("性能监控模块加载失败")
    
    return app


def register_error_handlers(app):
    """注册错误处理器"""
    from app.utils import error_response
    from app.extensions import db
    
    @app.errorhandler(404)
    def not_found(error):
        return error_response("资源未找到", 404)
    
    @app.errorhandler(500)
    def internal_error(error):
        db.session.rollback()
        return error_response("服务器内部错误", 500)
    
    @app.errorhandler(400)
    def bad_request(error):
        return error_response("请求参数错误", 400)


def register_jwt_handlers(app):
    """注册JWT错误处理器"""
    from app.utils import error_response
    
    @jwt.expired_token_loader
    def expired_token_callback(jwt_header, jwt_payload):
        return error_response("令牌已过期", 401)
    
    @jwt.invalid_token_loader
    def invalid_token_callback(error):
        return error_response("无效令牌", 401)
    
    @jwt.unauthorized_loader
    def missing_token_callback(error):
        return error_response("缺少授权令牌", 401)
