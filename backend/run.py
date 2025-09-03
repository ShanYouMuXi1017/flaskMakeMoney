#!/usr/bin/env python
import os
from app import create_app
from flask_migrate import upgrade


def deploy():
    """部署函数"""
    app = create_app(os.getenv('FLASK_ENV') or 'production')
    
    with app.app_context():
        # 创建数据库表
        from app.extensions import db
        from app.models import User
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


if __name__ == '__main__':
    app = create_app()
    app.run(host='0.0.0.0', port=5000, debug=True)
