"""
=============================================================================
模块：个人中心（auth）
=============================================================================
负责人：角色2
涉及数据表：users, checkins

功能清单：
  - POST /api/auth/register        → 用户注册
  - POST /api/auth/login           → 用户登录
  - POST /api/auth/logout          → 用户注销
  - GET  /api/auth/profile         → 获取个人中心信息（用户信息 + 打卡日历 + 运动统计）
  - PUT  /api/auth/password        → 修改密码
  - POST /api/auth/avatar          → 头像上传
  - PUT  /api/auth/profile         → 编辑个人资料（身高/体重/运动偏好）
  - POST /api/auth/checkin         → 新增打卡记录
  - GET  /api/auth/checkin/stats   → 本周/本月运动数据汇总
=============================================================================
"""

from flask import Blueprint

# 创建蓝图
# template_folder: 本模块的 HTML 模板目录
auth_bp = Blueprint(
    "auth",
    __name__,
    template_folder="templates",
)
