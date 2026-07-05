"""
=============================================================================
模块：后台-系统监管（admin_system）
=============================================================================
负责人：角色6
涉及数据表：users, questions, messages

功能清单：
  - GET    /api/admin/system/users                  → 用户列表
  - PUT    /api/admin/system/users/<int:id>/freeze   → 冻结账户
  - PUT    /api/admin/system/users/<int:id>/unfreeze → 解冻账户
  - PUT    /api/admin/system/users/<int:id>/password → 重置密码
  - PUT    /api/admin/system/users/<int:id>/role     → 分配角色
  - DELETE /api/admin/system/questions/<int:id>      → 删除违规问答
  - PUT    /api/admin/system/questions/<int:id>/top  → 精选问答置顶
  - PUT    /api/admin/system/questions/<int:id>/untop→ 取消置顶
  - GET    /api/admin/system/messages                → 留言审核列表
  - PUT    /api/admin/system/messages/<int:id>/approve  → 通过留言
  - PUT    /api/admin/system/messages/<int:id>/reject   → 驳回留言
  - PUT    /api/admin/system/messages/<int:id>/reply    → 管理员回复
=============================================================================
"""

from flask import Blueprint

admin_system_bp = Blueprint(
    "admin_system",
    __name__,
    template_folder="templates",
)
