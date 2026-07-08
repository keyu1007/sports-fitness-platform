"""
===============================================
模块: 后台-内容管理 (admin_content) - 路由定义
===============================================
负责人: 徐思雨
涉及数据表: categories, contents, logs
"""

from flask import request, jsonify, render_template
from . import admin_content_bp

from utils.db import get_db
from utils.response import success, error
from utils.logger import log_operation
from datetime import datetime
import os
from werkzeug.utils import secure_filename

# ------------------- 基础配置 -------------------
UPLOAD_FOLDER = os.path.join(os.getcwd(), 'static/uploads')
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'mp4'}
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# ------------------- 页面路由 -------------------
@admin_content_bp.route('/categories/page')
def categories_page():
    return render_template('admin_categories.html')

@admin_content_bp.route('/contents/page')
def contents_page():
    return render_template('admin_contents.html')

# ------------------- 分类管理接口 -------------------
@admin_content_bp.route('/categories', methods=['GET'])
def get_categories():
    db = get_db()
    cursor = db.cursor()
    cursor.execute("SELECT * FROM category ORDER BY sort_weight DESC, id DESC")
    categories = cursor.fetchall()
    return success(data=categories)

@admin_content_bp.route('/categories', methods=['POST'])
def add_category():
    data = request.json
    name = data.get('name')
    sort_weight = data.get('sort_weight', 0)
    if not name:
        return error(msg="分类名称不能为空")
    db = get_db()
    cursor = db.cursor()
    cursor.execute(
        "INSERT INTO category (name, sort_weight, created_at) VALUES (%s, %s, %s)",
        (name, sort_weight, datetime.now())
    )
    db.commit()
    log_operation(user_id=1, action="新增分类", detail=f"分类名称：{name}")
    return success(msg="分类新增成功")

@admin_content_bp.route('/categories/<int:cid>', methods=['PUT'])
def update_category(cid):
    data = request.json
    name = data.get('name')
    sort_weight = data.get('sort_weight', 0)
    if not name:
        return error(msg="分类名称不能为空")
    db = get_db()
    cursor = db.cursor()
    cursor.execute(
        "UPDATE category SET name=%s, sort_weight=%s WHERE id=%s",
        (name, sort_weight, cid)
    )
    db.commit()
    log_operation(user_id=1, action="编辑分类", detail=f"分类ID：{cid}，新名称：{name}")
    return success(msg="分类编辑成功")

@admin_content_bp.route('/categories/<int:cid>', methods=['DELETE'])
def delete_category(cid):
    db = get_db()
    cursor = db.cursor()
    cursor.execute("DELETE FROM category WHERE id=%s", (cid,))
    db.commit()
    log_operation(user_id=1, action="删除分类", detail=f"分类ID：{cid}")
    return success(msg="分类删除成功")

# ------------------- 内容管理接口 -------------------
@admin_content_bp.route('/contents', methods=['GET'])
def get_contents():
    keyword = request.args.get('keyword', '')
    status = request.args.get('status', type=int)
    sql = "SELECT c.*, cat.name AS category_name FROM content c LEFT JOIN category cat ON c.category_id = cat.id WHERE 1=1"
    params = []
    if keyword:
        sql += " AND c.title LIKE %s"
        params.append(f"%{keyword}%")
    if status is not None:
        sql += " AND c.status = %s"
        params.append(status)
    sql += " ORDER BY c.created_at DESC"
    db = get_db()
    cursor = db.cursor()
    cursor.execute(sql, params)
    contents = cursor.fetchall()
    return success(data=contents)

@admin_content_bp.route('/contents', methods=['POST'])
def add_content():
    title = request.form.get('title')
    category_id = request.form.get('category_id', type=int)
    content = request.form.get('content')
    status = request.form.get('status', type=int, default=1)
    if not title or not category_id:
        return error(msg="标题和分类不能为空")
    cover_url = None
    if 'cover' in request.files:
        file = request.files['cover']
        if file and allowed_file(file.filename):
            filename = secure_filename(f"{datetime.now().strftime('%Y%m%d%H%M%S')}_{file.filename}")
            file_path = os.path.join(UPLOAD_FOLDER, filename)
            file.save(file_path)
            cover_url = f"/static/uploads/{filename}"
    db = get_db()
    cursor = db.cursor()
    cursor.execute(
        """INSERT INTO content (title, category_id, content, cover_url, status, created_at)
           VALUES (%s, %s, %s, %s, %s, %s)""",
        (title, category_id, content, cover_url, status, datetime.now())
    )
    db.commit()
    log_operation(user_id=1, action="发布内容", detail=f"内容标题：{title}")
    return success(msg="内容发布成功")

@admin_content_bp.route('/contents/<int:cid>', methods=['PUT'])
def update_content(cid):
    title = request.form.get('title')
    category_id = request.form.get('category_id', type=int)
    content = request.form.get('content')
    status = request.form.get('status', type=int)
    
    if not title or not category_id:
        return error(msg="标题和分类不能为空")

    db = get_db()
    cursor = db.cursor()
    # 移除 updated_at
    cursor.execute(
        """UPDATE content 
           SET title=%s, category_id=%s, content=%s, status=%s 
           WHERE id=%s""",
        (title, category_id, content, status, cid)
    )
    db.commit()
    log_operation(user_id=1, action="编辑内容", detail=f"内容ID：{cid}，新标题：{title}")
    return success(msg="内容修改成功")

# ------------------- 文件上传接口 -------------------
@admin_content_bp.route('/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return error(msg="没有文件上传")
    file = request.files['file']
    if file.filename == '':
        return error(msg="文件名为空")
    if file and allowed_file(file.filename):
        filename = secure_filename(f"{datetime.now().strftime('%Y%m%d%H%M%S')}_{file.filename}")
        file_path = os.path.join(UPLOAD_FOLDER, filename)
        file.save(file_path)
        return success(data={"url": f"/static/uploads/{filename}"})
    return error(msg="文件格式不支持")