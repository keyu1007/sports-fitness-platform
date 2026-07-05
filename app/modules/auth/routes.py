"""
=============================================================================
模块：个人中心（auth）- 路由定义
=============================================================================
负责人：角色2
涉及数据表：users, checkins

API 路由列表：
  POST /api/auth/register        → 用户注册
  POST /api/auth/login           → 用户登录
  POST /api/auth/logout          → 用户注销
  GET  /api/auth/profile         → 获取个人中心信息
  PUT  /api/auth/password        → 修改密码
  POST /api/auth/avatar          → 头像上传
  PUT  /api/auth/profile         → 编辑个人资料
  POST /api/auth/checkin         → 新增打卡记录
  GET  /api/auth/checkin/stats   → 运动数据汇总
=============================================================================
"""

from flask import request, session, render_template
from app.modules.auth import auth_bp
from app.models.db import get_db
from utils.response import success, error
from utils.auth import login_required, get_current_user, login_user, logout_user, hash_password, verify_password
from utils.upload import upload_file


# =============================================================================
# TODO: 请在此处实现以下路由函数
# =============================================================================
# 1. 注册 POST /api/auth/register
#    - 接收参数：username, password, email, phone (可选)
#    - 校验用户名是否已存在
#    - 使用 hash_password() 加密密码
#    - INSERT INTO users
#    - 返回 success(msg="注册成功")
#
# 2. 登录 POST /api/auth/login
#    - 接收参数：username, password
#    - 查询用户是否存在、状态是否正常
#    - 使用 verify_password() 验证密码
#    - 调用 login_user() 保存登录状态
#    - 返回 success(data={"user": {...}})
#
# 3. 注销 POST /api/auth/logout
#    - 调用 logout_user() 清除 session
#    - 返回 success(msg="已安全退出")
#
# 4. 个人中心 GET /api/auth/profile
#    - 使用 @login_required 装饰器
#    - 从 v_user_profile 视图查询用户综合信息
#    - 查询本月的打卡记录列表
#    - 返回用户信息 + 打卡日历 + 运动统计
#
# 5. 修改密码 PUT /api/auth/password
#    - 使用 @login_required 装饰器
#    - 接收参数：old_password, new_password
#    - 验证旧密码正确性
#    - 使用 hash_password() 加密新密码并更新
#
# 6. 头像上传 POST /api/auth/avatar
#    - 使用 @login_required 装饰器
#    - 调用 upload_file() 上传头像图片
#    - 更新 users.avatar 字段
#
# 7. 编辑个人资料 PUT /api/auth/profile
#    - 使用 @login_required 装饰器
#    - 接收参数：height, weight, fitness_goal, email, phone
#    - UPDATE users SET ...
#
# 8. 新增打卡 POST /api/auth/checkin
#    - 使用 @login_required 装饰器
#    - 接收参数：checkin_date, exercise_type, duration, calories, note
#    - INSERT INTO checkins
#
# 9. 运动统计 GET /api/auth/checkin/stats
#    - 使用 @login_required 装饰器
#    - 调用存储过程 sp_user_checkin_stats
#    - 或手动查询本周/本月的打卡汇总数据
# =============================================================================


# ------ 示例路由（开发时请替换/删除）------
@auth_bp.route("/status", methods=["GET"])
def status():
    """模块状态检查（开发完成后可删除）"""
    return success(data={
        "module": "个人中心",
        "status": "待开发",
        "developer": "角色2",
        "tables": ["users", "checkins"],
    })


# ------ 页面路由（前端页面渲染）------
@auth_bp.route("/login", methods=["GET"])
def login_page():
    """登录页面"""
    return render_template("login.html")


@auth_bp.route("/register", methods=["GET"])
def register_page():
    """注册页面"""
    return render_template("register.html")


@auth_bp.route("/profile", methods=["GET"])
def profile_page():
    """个人中心页面"""
    return render_template("profile.html")
