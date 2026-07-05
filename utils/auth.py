"""
=============================================================================
体育健身指导平台 - 登录验证与权限控制工具
=============================================================================
提供装饰器和辅助函数，用于保护路由接口。

使用示例：

    # 要求登录（任何角色）
    @auth_bp.route("/profile", methods=["GET"])
    @login_required
    def profile():
        user = get_current_user()
        return success(data=user)

    # 要求特定角色
    @admin_system_bp.route("/users", methods=["GET"])
    @role_required(["admin"])
    def user_list():
        return success(data=query_all_users())

    # 获取当前登录用户信息
    current_user = get_current_user()
    user_id = current_user["id"]
=============================================================================
"""

from functools import wraps
from flask import session, request

from utils.response import error


# =============================================================================
# 登录验证装饰器
# =============================================================================
def login_required(func):
    """
    登录验证装饰器

    功能：
      1. 检查 session 中是否存在 user_id，判断用户是否登录
      2. 未登录则返回 401 错误
      3. 已登录则正常执行被装饰的路由函数

    使用方式：
      @auth_bp.route("/info")
      @login_required
      def get_info():
          ...
    """
    @wraps(func)
    def wrapper(*args, **kwargs):
        # 检查 session 中是否有用户登录标识
        if "user_id" not in session:
            return error(msg="请先登录", code=401)

        # 校验 session 完整性
        if "user_role" not in session:
            # session 数据异常，清除并提示重新登录
            session.clear()
            return error(msg="会话异常，请重新登录", code=401)

        # 已登录，继续执行
        return func(*args, **kwargs)

    return wrapper


# =============================================================================
# 角色权限验证装饰器
# =============================================================================
def role_required(roles):
    """
    角色权限验证装饰器

    功能：
      1. 先验证是否登录（未登录返回 401）
      2. 再验证当前用户角色是否在允许的角色列表中
      3. 无权限则返回 403 错误

    参数:
      roles (list): 允许访问的角色列表，如 ["admin"]、["admin", "coach"]

    使用方式：
      @admin_system_bp.route("/users/delete/<int:uid>")
      @role_required(["admin"])   # 仅管理员可删除用户
      def delete_user(uid):
          ...
    """
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            # --- 第一步：验证登录 ---
            if "user_id" not in session:
                return error(msg="请先登录", code=401)

            # --- 第二步：验证角色 ---
            user_role = session.get("user_role", "")
            if user_role not in roles:
                return error(msg="权限不足，无法执行此操作", code=403)

            # 权限验证通过
            return func(*args, **kwargs)
        return wrapper
    return decorator


# =============================================================================
# 获取当前登录用户信息
# =============================================================================
def get_current_user():
    """
    获取当前登录用户的基本信息（从 session 中读取）

    返回:
      dict: 包含 id, username, role 等字段，若未登录则返回 None

    注意:
      不要将敏感信息（如密码）存入 session
      如需完整用户信息，请根据 session["user_id"] 从数据库查询

    使用示例:
      user = get_current_user()
      if user:
          print(f"当前用户: {user['username']}, 角色: {user['role']}")
    """
    if "user_id" not in session:
        return None

    return {
        "id": session.get("user_id"),
        "username": session.get("username"),
        "role": session.get("user_role"),
    }


# =============================================================================
# 登录：将用户信息写入 session
# =============================================================================
def login_user(user_dict):
    """
    登录操作：将用户信息写入 Flask session

    参数:
      user_dict (dict): 用户数据字典，至少包含：
                        - id (int):        用户ID
                        - username (str):  用户名
                        - role (str):      角色 (admin / coach / user)

    使用示例:
      user = query_user_by_name("admin")
      login_user(user)
    """
    session.permanent = True   # 启用持久化 session（过期时间由配置决定）
    session["user_id"] = user_dict["id"]
    session["username"] = user_dict["username"]
    session["user_role"] = user_dict["role"]


# =============================================================================
# 登出：清除 session
# =============================================================================
def logout_user():
    """
    登出操作：清除当前用户的 session

    使用示例:
      logout_user()
      return success(msg="已安全退出")
    """
    session.clear()


# =============================================================================
# 密码加密与验证（基于 werkzeug.security）
# =============================================================================
from werkzeug.security import generate_password_hash, check_password_hash


def hash_password(password):
    """
    对明文密码进行加密（注册 / 重置密码时调用）

    参数:
      password (str): 明文密码

    返回:
      str: 加密后的哈希字符串

    注意:
      使用 werkzeug 内置的 scrypt 算法（或 pbkdf2:sha256），
      每次加密结果不同（自动加盐），安全性高。
    """
    return generate_password_hash(password)


def verify_password(password, password_hash):
    """
    验证明文密码与哈希密码是否匹配（登录时调用）

    参数:
      password      (str): 用户输入的明文密码
      password_hash (str): 数据库中存储的哈希密码

    返回:
      bool: True=匹配, False=不匹配
    """
    return check_password_hash(password_hash, password)
