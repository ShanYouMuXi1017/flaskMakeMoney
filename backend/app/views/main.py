from flask import Blueprint, request
from app.utils import success_response, error_response, jwt_required_with_user, admin_required, paginate_query, validate_json
from app.models import User
from app.extensions import db

main_bp = Blueprint('main', __name__)


@main_bp.route('/health', methods=['GET'])
def health_check():
    """健康检查接口"""
    return success_response(
        data={"status": "healthy"},
        message="服务正常运行"
    )


@main_bp.route('/users', methods=['GET'])
@jwt_required_with_user
def get_users(current_user):
    """获取用户列表（需要登录）"""
    query = User.query.filter_by(is_active=True)
    result = paginate_query(query)
    
    return success_response(
        data=result,
        message="获取用户列表成功"
    )
