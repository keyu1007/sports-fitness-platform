"""
=============================================================================
模块：后台-内容管理（admin_content）- 路由定义
=============================================================================
负责人：角色5
涉及数据表：categories, contents, logs

API 路由列表：
  GET    /api/admin/content/categories           → 分类列表
  POST   /api/admin/content/categories           → 新增分类
  PUT    /api/admin/content/categories/<int:id>  → 编辑分类
  DELETE /api/admin/content/categories/<int:id>  → 删除分类
  GET    /api/admin/content/contents             → 内容列表（含状态筛选）
  POST   /api/admin/content/contents             → 发布内容
  PUT    /api/admin/content/contents/<int:id>    → 编辑内容
  PUT    /api/admin/content/contents/<int:id>/archive  → 下架内容
  POST   /api/admin/content/upload               → 文件上传
=============================================================================
"""

from flask import request, render_template
from app.modules.admin_content import admin_content_bp
from app.models.db import get_db
from utils.response import success, error
from utils.auth import login_required, role_required, get_current_user
from utils.upload import upload_file
from utils.logger import log_operation


# =============================================================================
# TODO: 请在此处实现以下路由函数
# =============================================================================
# 1. 分类管理 CRUD
#    - 分类列表 GET：支持 sort_order 排序
#    - 新增分类 POST：name, description, sort_order
#    - 编辑分类 PUT：支持修改排序权重
#    - 删除分类 DELETE：检查是否有内容引用，有引用则禁止删除
#
# 2. 内容管理 CRUD
#    - 内容列表 GET：支持按 category_id, content_type, status 筛选 + 分页
#    - 发布内容 POST：title, category_id, content_type, content_text, cover_image, video_url, author
#      → INSERT INTO contents + 写入操作日志 (使用 log_operation())
#    - 编辑内容 PUT：更新字段
#    - 下架内容 PUT：status = 'archived'
#
# 3. 文件上传 POST /api/admin/content/upload
#    - 使用 @login_required + @role_required(['admin', 'coach']) 装饰器
#    - 支持图片和视频上传
#    - 返回文件 URL
#
# 4. (加分) Excel 导入导出
#    - 导出 GET：将 contents 表数据导出为 .xlsx 文件
#    - 导入 POST：解析上传的 .xlsx 文件并批量写入数据库
# =============================================================================


# ------ 示例路由 ------
@admin_content_bp.route("/status", methods=["GET"])
def status():
    """模块状态检查"""
    return success(data={
        "module": "后台-内容管理",
        "status": "待开发",
        "developer": "角色5",
        "tables": ["categories", "contents", "logs"],
    })


# ------ 页面路由 ------
@admin_content_bp.route("/categories", methods=["GET"])
def categories_page():
    """分类管理页面"""
    return render_template("admin_categories.html")


@admin_content_bp.route("/contents", methods=["GET"])
def contents_page():
    """内容管理页面"""
    return render_template("admin_contents.html")
