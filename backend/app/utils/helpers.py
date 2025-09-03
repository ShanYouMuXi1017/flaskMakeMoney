from functools import wraps
from flask import jsonify, request, current_app
from flask_jwt_extended import verify_jwt_in_request, get_jwt_identity
from app.models import User


def success_response(data=None, message="操作成功", code=200):
    """成功响应格式"""
    response = {
        "code": code,
        "message": message,
        "success": True
    }
    if data is not None:
        response["data"] = data
    return jsonify(response), code


def error_response(message="操作失败", code=400, errors=None):
    """错误响应格式"""
    response = {
        "code": code,
        "message": message,
        "success": False
    }
    if errors:
        response["errors"] = errors
    return jsonify(response), code


def validate_json(*required_fields):
    """验证JSON请求装饰器"""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if not request.is_json:
                return error_response("请求必须是JSON格式", 400)
            
            data = request.get_json()
            missing_fields = []
            
            for field in required_fields:
                if field not in data or not data[field]:
                    missing_fields.append(field)
            
            if missing_fields:
                return error_response(
                    f"缺少必要字段: {', '.join(missing_fields)}", 
                    400
                )
            
            return f(*args, **kwargs)
        return decorated_function
    return decorator


def jwt_required_with_user(f):
    """JWT验证装饰器，返回当前用户"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        try:
            verify_jwt_in_request()
            current_user_id = int(get_jwt_identity())  # 转换为整数
            current_user = User.query.get(current_user_id)
            
            if not current_user:
                return error_response("用户不存在", 401)
            
            if not current_user.is_active:
                return error_response("用户已被禁用", 401)
            
            return f(current_user, *args, **kwargs)
        except Exception as e:
            return error_response("认证失败", 401)
    
    return decorated_function


def admin_required(f):
    """管理员权限装饰器"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        try:
            verify_jwt_in_request()
            current_user_id = int(get_jwt_identity())  # 转换为整数
            print(f"JWT验证成功，用户ID: {current_user_id}")  # 调试日志
            
            current_user = User.query.get(current_user_id)
            
            if not current_user:
                print(f"用户不存在: {current_user_id}")  # 调试日志
                return error_response("用户不存在", 401)
            
            if not current_user.is_admin:
                print(f"用户非管理员: {current_user.username}")  # 调试日志
                return error_response("需要管理员权限", 403)
            
            print(f"管理员验证成功: {current_user.username}")  # 调试日志
            return f(current_user, *args, **kwargs)
        except Exception as e:
            print(f"JWT验证失败: {str(e)}")  # 调试日志
            return error_response("认证失败", 401)
    
    return decorated_function


def paginate_query(query, page=1, per_page=10):
    """查询分页工具"""
    try:
        page = int(request.args.get('page', page))
        per_page = int(request.args.get('per_page', per_page))
        per_page = min(per_page, 100)  # 限制每页最大数量
    except (ValueError, TypeError):
        page = 1
        per_page = 10
    
    pagination = query.paginate(
        page=page,
        per_page=per_page,
        error_out=False
    )
    
    return {
        'items': [item.to_dict() for item in pagination.items],
        'pagination': {
            'page': pagination.page,
            'per_page': pagination.per_page,
            'total': pagination.total,
            'pages': pagination.pages,
            'has_prev': pagination.has_prev,
            'has_next': pagination.has_next,
            'prev_num': pagination.prev_num,
            'next_num': pagination.next_num
        }
    }
