from flask import Blueprint, request
from app.utils import success_response, error_response, admin_required, paginate_query, validate_json
from app.models import User
from app.extensions import db
from werkzeug.security import generate_password_hash

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')


@admin_bp.route('/users', methods=['GET'])
@admin_required
def get_all_users(current_user):
    """获取所有用户（管理员专用）"""
    query = User.query
    result = paginate_query(query)
    
    return success_response(
        data=result,
        message="获取用户列表成功"
    )


@admin_bp.route('/users/<int:user_id>', methods=['PUT'])
@admin_required
@validate_json('username', 'email')
def update_user(current_user, user_id):
    """更新用户信息（管理员专用）"""
    user = User.query.get_or_404(user_id)
    data = request.get_json()
    
    try:
        # 检查用户名和邮箱是否已存在
        existing_user = User.query.filter(
            User.id != user_id,
            (User.username == data['username']) | (User.email == data['email'])
        ).first()
        
        if existing_user:
            return error_response("用户名或邮箱已存在", 400)
        
        user.username = data['username']
        user.email = data['email']
        user.is_admin = data.get('is_admin', user.is_admin)
        user.is_active = data.get('is_active', user.is_active)
        
        # 如果有新密码，则更新
        if data.get('password'):
            user.password_hash = generate_password_hash(data['password'])
        
        db.session.commit()
        
        return success_response(
            data=user.to_dict(),
            message="用户信息更新成功"
        )
    
    except Exception as e:
        db.session.rollback()
        return error_response("更新用户信息失败", 500)


@admin_bp.route('/users/<int:user_id>', methods=['DELETE'])
@admin_required
def delete_user(current_user, user_id):
    """删除用户（管理员专用）"""
    if user_id == current_user.id:
        return error_response("不能删除自己的账户", 400)
    
    user = User.query.get_or_404(user_id)
    
    try:
        # 软删除：设置为非活跃状态
        user.is_active = False
        db.session.commit()
        
        return success_response(message="用户已禁用")
    
    except Exception as e:
        db.session.rollback()
        return error_response("删除用户失败", 500)


@admin_bp.route('/users/<int:user_id>/activate', methods=['POST'])
@admin_required
def activate_user(current_user, user_id):
    """激活用户（管理员专用）"""
    user = User.query.get_or_404(user_id)
    
    try:
        user.is_active = True
        db.session.commit()
        
        return success_response(message="用户已激活")
    
    except Exception as e:
        db.session.rollback()
        return error_response("激活用户失败", 500)


@admin_bp.route('/stats', methods=['GET'])
@admin_required
def get_stats(current_user):
    """获取系统统计信息（管理员专用）"""
    try:
        total_users = User.query.count()
        active_users = User.query.filter_by(is_active=True).count()
        
        stats = {
            'users': {
                'total': total_users,
                'active': active_users,
                'inactive': total_users - active_users
            }
        }
        
        return success_response(
            data=stats,
            message="获取统计信息成功"
        )
    
    except Exception as e:
        return error_response("获取统计信息失败", 500)
