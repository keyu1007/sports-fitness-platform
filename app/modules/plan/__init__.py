"""
=============================================================================
模块：健身计划与智能推荐（plan）
=============================================================================
负责人：角色9（拓展功能 - 蔡昊辰）
涉及数据表：plans, users, categories, contents

功能清单：
  - GET  /api/plan/recommend        → 智能推荐教学内容
  - GET  /api/plan/list             → 获取当前用户的所有计划
  - POST /api/plan/create           → 创建新计划
  - PUT  /api/plan/<int:id>         → 修改计划
  - DELETE /api/plan/<int:id>       → 删除计划
  - POST /api/plan/remind           → 设置提醒时间
=============================================================================
"""

from flask import Blueprint

plan_bp = Blueprint(
    "plan",
    __name__,
    template_folder="templates",
)
