"""
=============================================================================
模块：后台-内容管理（admin_content）
=============================================================================
负责人：角色5
涉及数据表：categories, contents, logs

功能清单：
  - GET/POST         /api/admin/content/categories        → 分类列表 / 新增分类
  - PUT/DELETE        /api/admin/content/categories/<int:id> → 编辑/删除分类
  - GET/POST         /api/admin/content/contents          → 内容列表 / 发布内容
  - PUT/DELETE        /api/admin/content/contents/<int:id>  → 编辑/下架内容
  - POST             /api/admin/content/upload            → 文件上传（图片/视频）
  - (加分) GET/POST   /api/admin/content/excel            → Excel导入/导出
=============================================================================
"""

from flask import Blueprint

admin_content_bp = Blueprint(
    "admin_content",
    __name__,
    template_folder="templates",
)
