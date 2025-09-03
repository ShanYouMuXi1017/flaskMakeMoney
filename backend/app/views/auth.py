from flask import Blueprint, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.extensions import db
from app.models import User
from app.utils import success_response, error_response, validate_json, jwt_required_with_user

auth_bp = Blueprint('auth', __name__, url_prefix='/auth')


@auth_bp.route('/register', methods=['POST'])
@validate_json('username', 'email', 'password')
def register():
    """用户注册"""
    data = request.get_json()
    
    # 检查用户名是否已存在
    if User.query.filter_by(username=data['username']).first():
        return error_response("用户名已存在", 400)
    
    # 检查邮箱是否已存在
    if User.query.filter_by(email=data['email']).first():
        return error_response("邮箱已存在", 400)
    
    # 密码长度验证
    if len(data['password']) < 6:
        return error_response("密码长度至少6位", 400)
    
    try:
        # 创建新用户
        user = User(
            username=data['username'],
            email=data['email'],
            password=data['password']
        )
        
        db.session.add(user)
        db.session.commit()
        
        return success_response(
            data=user.to_dict(),
            message="注册成功",
            code=201
        )
    
    except Exception as e:
        db.session.rollback()
        return error_response("注册失败，请稍后重试", 500)


@auth_bp.route('/login', methods=['POST'])
@validate_json('username', 'password')
def login():
    """用户登录"""
    data = request.get_json()
    
    # 查找用户（支持用户名或邮箱登录）
    user = User.query.filter(
        (User.username == data['username']) | 
        (User.email == data['username'])
    ).first()
    
    if not user or not user.check_password(data['password']):
        return error_response("用户名或密码错误", 401)
    
    if not user.is_active:
        return error_response("账户已被禁用", 401)
    
    try:
        # 更新最后登录时间
        user.update_last_login()
        
        # 生成JWT令牌
        tokens = user.generate_tokens()
        
        return success_response(
            data={
                'user': user.to_dict(include_email=True),
                'tokens': tokens
            },
            message="登录成功"
        )
    
    except Exception as e:
        return error_response("登录失败，请稍后重试", 500)


@auth_bp.route('/me', methods=['GET'])
@jwt_required_with_user
def get_current_user(current_user):
    """获取当前用户信息"""
    return success_response(
        data=current_user.to_dict(include_email=True),
        message="获取用户信息成功"
    )


@auth_bp.route('/logout', methods=['POST'])
@jwt_required()
def logout():
    """用户登出"""
    # 在实际应用中，可以将JWT加入黑名单
    # 这里简单返回成功消息
    return success_response(message="登出成功")


@auth_bp.route('/change-password', methods=['POST'])
@jwt_required_with_user
@validate_json('old_password', 'new_password')
def change_password(current_user):
    """修改密码"""
    data = request.get_json()
    
    # 验证旧密码
    if not current_user.check_password(data['old_password']):
        return error_response("原密码错误", 400)
    
    # 验证新密码长度
    if len(data['new_password']) < 6:
        return error_response("新密码长度至少6位", 400)
    
    try:
        # 设置新密码
        current_user.set_password(data['new_password'])
        db.session.commit()
        
        return success_response(message="密码修改成功")
    
    except Exception as e:
        db.session.rollback()
        return error_response("密码修改失败，请稍后重试", 500)
