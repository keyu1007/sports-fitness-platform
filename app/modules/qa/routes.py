"""
=============================================================================
模块：问答社区（qa）- 路由定义 角色4
功能：
① 用户发布提问（标题、内容、分类）
② 问答广场：置顶优先、分类筛选、时间/热度/回答数分页排序
③ 问题详情+浏览自增+用户回复
④ 管理员/教练标记最佳答案
⑤ 管理员/教练置顶/取消置顶问答
⑥ 用户编辑/删除自己的提问，管理员可删除任何提问
⑦ 分类管理（仅管理员）：增删改查 + 软删除 + 恢复
页面路由前缀 /api/qa
=============================================================================
"""
from flask import request, render_template
from app.modules.qa import qa_bp
from app.models.db import get_db
from utils.response import success, error
from utils.auth import login_required, get_current_user, role_required
from utils.logger import log_operation


# ===================== 【数据API接口】 =====================

@qa_bp.route("/question", methods=["POST"])
@login_required
def create_question():
    """登录用户发布提问"""
    user = get_current_user()
    data = request.get_json()
    title = data.get("title", "").strip()
    content = data.get("content", "").strip()
    category_id = data.get("category_id")

    if not title or not content:
        return error(msg="标题和内容不能为空", code=400)

    db = get_db()
    try:
        sql = """
        INSERT INTO questions (user_id, title, content, category_id, view_count, answer_count, is_top, status, created_at)
        VALUES (%s, %s, %s, %s, 0, 0, 0, 'normal', NOW())
        """
        new_id = db.insert(sql, (user["id"], title, content, category_id))
        db.commit()
        return success(data={"question_id": new_id}, msg="提问发布成功")
    except Exception as e:
        db.rollback()
        return error(msg=f"发布失败：{str(e)}", code=500)


@qa_bp.route("/list", methods=["GET"])
def get_qa_list():
    """分页问答列表 API（返回 JSON）"""
    category_id = request.args.get("category_id")
    sort_by = request.args.get("sort_by", "time")
    page = request.args.get("page", 1, type=int)
    page_size = min(int(request.args.get("page_size", 10)), 100)

    if sort_by == "hot":
        order = "view_count DESC"
    elif sort_by == "answers":
        order = "answer_count DESC"
    else:
        order = "created_at DESC"

    db = get_db()
    where = ["q.status = 'normal'"]
    params = []
    if category_id:
        where.append("q.category_id = %s")
        params.append(category_id)
    where_sql = " AND ".join(where)

    count_sql = f"SELECT COUNT(*) total FROM questions q WHERE {where_sql}"
    total = db.query_one(count_sql, tuple(params))["total"]
    total_pages = (total + page_size - 1) // page_size
    offset = (page - 1) * page_size

    list_sql = f"""
    SELECT q.*, u.username, u.avatar, c.name category_name
    FROM questions q
    LEFT JOIN users u ON q.user_id = u.id
    LEFT JOIN categories c ON q.category_id = c.id
    WHERE {where_sql}
    ORDER BY q.is_top DESC, q.{order}
    LIMIT %s OFFSET %s
    """
    rows = db.query(list_sql, tuple(params + [page_size, offset]))

    return success(data={
        "page": page,
        "page_size": page_size,
        "total": total,
        "total_pages": total_pages,
        "has_prev": page > 1,
        "has_next": page < total_pages,
        "items": rows
    })


@qa_bp.route("/detail/<int:q_id>", methods=["GET"])
def qa_detail(q_id):
    """问题详情 API（返回 JSON）"""
    db = get_db()
    db.execute("UPDATE questions SET view_count=view_count+1 WHERE id=%s AND status='normal'", (q_id,))
    db.commit()

    q_sql = """
    SELECT q.*, u.username, u.avatar, c.name category_name
    FROM questions q
    LEFT JOIN users u ON q.user_id = u.id
    LEFT JOIN categories c ON q.category_id = c.id
    WHERE q.id=%s AND q.status='normal'
    """
    question = db.query_one(q_sql, (q_id,))
    if not question:
        return error(msg="问题不存在或已删除", code=404)

    ans_sql = """
    SELECT a.*, u.username, u.avatar
    FROM answers a
    LEFT JOIN users u ON a.user_id = u.id
    WHERE a.question_id=%s AND a.status='normal'
    ORDER BY a.is_best DESC, a.created_at ASC
    """
    answers = db.query(ans_sql, (q_id,))
    return success(data={"question": question, "answers": answers})


@qa_bp.route("/<int:q_id>/answer", methods=["POST"])
@login_required
def answer_question(q_id):
    """回复问题"""
    user = get_current_user()
    data = request.get_json()
    content = data.get("content", "").strip()
    if not content:
        return error(msg="回复内容不能为空", code=400)
    db = get_db()
    try:
        db.execute(
            "INSERT INTO answers (question_id, user_id, content, is_best, status, created_at) VALUES (%s,%s,%s,0,'normal',NOW())",
            (q_id, user["id"], content)
        )
        db.execute("UPDATE questions SET answer_count=answer_count+1 WHERE id=%s", (q_id,))
        db.commit()
        return success(msg="回复成功")
    except Exception as e:
        db.rollback()
        return error(msg=f"回复失败：{str(e)}", code=500)


@qa_bp.route("/answer/<int:ans_id>/best", methods=["PUT"])
@login_required
def set_best_answer(ans_id):
    """标记/取消最佳答案（仅admin/coach）"""
    user = get_current_user()
    if user["role"] not in ("admin", "coach"):
        return error(msg="权限不足，仅教练、管理员可标记最佳答案", code=403)

    db = get_db()
    ans_info = db.query_one("SELECT question_id, is_best FROM answers WHERE id=%s", (ans_id,))
    if not ans_info:
        return error(msg="该回复不存在", code=404)
    qid = ans_info["question_id"]

    try:
        # 如果已是最佳，则取消；否则先取消同问题其他最佳，再设为最佳
        if ans_info["is_best"] == 1:
            db.execute("UPDATE answers SET is_best=0 WHERE id=%s", (ans_id,))
        else:
            db.execute("UPDATE answers SET is_best=0 WHERE question_id=%s", (qid,))
            db.execute("UPDATE answers SET is_best=1 WHERE id=%s", (ans_id,))
        db.commit()
        return success(msg="最佳答案状态已更新")
    except Exception as e:
        db.rollback()
        return error(msg=f"操作失败：{str(e)}", code=500)


@qa_bp.route("/question/<int:q_id>", methods=["PUT"])
@login_required
def update_question(q_id):
    """编辑提问（仅作者本人）"""
    user = get_current_user()
    data = request.get_json()
    title = data.get("title", "").strip()
    content = data.get("content", "").strip()
    category_id = data.get("category_id")
    if not title or not content:
        return error(msg="标题和内容不能为空", code=400)
    db = get_db()
    q = db.query_one("SELECT user_id FROM questions WHERE id=%s AND status='normal'", (q_id,))
    if not q:
        return error(msg="问题不存在", code=404)
    if q["user_id"] != user["id"]:
        return error(msg="无权修改此问题", code=403)
    db.execute(
        "UPDATE questions SET title=%s, content=%s, category_id=%s WHERE id=%s",
        (title, content, category_id, q_id)
    )
    db.commit()
    return success(msg="更新成功")


@qa_bp.route("/question/<int:q_id>", methods=["DELETE"])
@login_required
def delete_question(q_id):
    """
    删除提问（软删除：将 status 改为 'deleted'）
    - 作者本人可删除自己的提问
    - 管理员可删除任何提问
    """
    user = get_current_user()
    db = get_db()

    q = db.query_one("SELECT user_id FROM questions WHERE id=%s AND status='normal'", (q_id,))
    if not q:
        return error(msg="问题不存在或已删除", code=404)

    if q["user_id"] != user["id"] and user["role"] != "admin":
        return error(msg="无权删除此问题", code=403)

    try:
        db.execute("UPDATE questions SET status='deleted' WHERE id=%s", (q_id,))
        db.commit()
        return success(msg="问题已删除")
    except Exception as e:
        db.rollback()
        return error(msg=f"删除失败：{str(e)}", code=500)


@qa_bp.route("/question/<int:q_id>/top", methods=["PUT"])
@login_required
def toggle_top_question(q_id):
    """切换问答置顶状态（仅 admin/coach）"""
    user = get_current_user()
    if user["role"] not in ("admin", "coach"):
        return error(msg="权限不足，仅教练、管理员可设置置顶", code=403)

    db = get_db()
    q = db.query_one("SELECT is_top FROM questions WHERE id=%s AND status='normal'", (q_id,))
    if not q:
        return error(msg="问题不存在或已删除", code=404)

    new_top = 0 if q["is_top"] == 1 else 1
    try:
        db.execute("UPDATE questions SET is_top=%s WHERE id=%s", (new_top, q_id))
        db.commit()
        return success(msg="置顶状态已切换" if new_top == 1 else "已取消置顶", data={"is_top": new_top})
    except Exception as e:
        db.rollback()
        return error(msg=f"操作失败：{str(e)}", code=500)


# ===================== 【分类管理接口（仅管理员）】 =====================

@qa_bp.route("/admin/categories", methods=["GET"])
@role_required(["admin"])
def admin_get_categories():
    """获取全部分类（未删除的）"""
    db = get_db()
    rows = db.query(
        "SELECT id, name, description, sort_order, status, created_at FROM categories WHERE deleted_at IS NULL ORDER BY sort_order DESC, id"
    )
    return success(data=rows)


@qa_bp.route("/admin/categories/deleted", methods=["GET"])
@role_required(["admin"])
def admin_get_deleted_categories():
    """获取已删除的分类"""
    db = get_db()
    rows = db.query(
        "SELECT id, name, description, sort_order, status, created_at, deleted_at FROM categories WHERE deleted_at IS NOT NULL ORDER BY deleted_at DESC"
    )
    return success(data=rows)


@qa_bp.route("/admin/categories", methods=["POST"])
@role_required(["admin"])
def admin_create_category():
    """新增分类"""
    data = request.get_json()
    name = data.get("name", "").strip()
    description = data.get("description", "").strip()
    sort_order = data.get("sort_order", 0)
    if not name:
        return error(msg="分类名称不能为空", code=400)
    db = get_db()
    try:
        exist = db.query_one("SELECT id FROM categories WHERE name = %s AND deleted_at IS NULL", (name,))
        if exist:
            return error(msg="分类名称已存在", code=409)
        cat_id = db.insert(
            "INSERT INTO categories (name, description, sort_order, status, created_at) VALUES (%s, %s, %s, 'active', NOW())",
            (name, description, sort_order)
        )
        db.commit()
        # 记录操作日志
        try:
            user = get_current_user()
            user_id = user["id"] if user else 1
            log_operation(
                user_id=user_id,
                action="添加分类",
                target_type="category",
                target_id=cat_id,
                detail=f"添加分类：{name}（描述：{description or '无'}，排序：{sort_order}）"
            )
        except Exception as log_err:
            print(f"[日志记录失败] {log_err}")
        return success(data={"id": cat_id}, msg="分类添加成功")
    except Exception as e:
        db.rollback()
        print(f"[添加分类异常] {e}")
        return error(msg=f"添加失败：{str(e)}", code=500)


@qa_bp.route("/admin/categories/<int:c_id>", methods=["PUT"])
@role_required(["admin"])
def admin_update_category(c_id):
    """编辑分类"""
    data = request.get_json()
    name = data.get("name", "").strip()
    description = data.get("description", "").strip()
    sort_order = data.get("sort_order", 0)
    if not name:
        return error(msg="分类名称不能为空", code=400)
    db = get_db()
    try:
        old = db.query_one("SELECT name, description, sort_order FROM categories WHERE id=%s AND deleted_at IS NULL", (c_id,))
        if not old:
            return error(msg="分类不存在", code=404)
        exist = db.query_one("SELECT id FROM categories WHERE name = %s AND id != %s AND deleted_at IS NULL", (name, c_id))
        if exist:
            return error(msg="分类名称已存在", code=409)
        db.execute(
            "UPDATE categories SET name=%s, description=%s, sort_order=%s WHERE id=%s",
            (name, description, sort_order, c_id)
        )
        db.commit()
        # 记录操作日志
        try:
            user = get_current_user()
            user_id = user["id"] if user else 1
            changes = []
            if old["name"] != name:
                changes.append(f"名称：'{old['name']}' → '{name}'")
            if old["description"] != description:
                changes.append(f"描述：'{old['description'] or '无'}' → '{description or '无'}'")
            if old["sort_order"] != sort_order:
                changes.append(f"排序：{old['sort_order']} → {sort_order}")
            detail = f"修改分类 ID={c_id}：{'；'.join(changes)}" if changes else f"修改分类 ID={c_id}（无变更）"
            log_operation(
                user_id=user_id,
                action="修改分类",
                target_type="category",
                target_id=c_id,
                detail=detail
            )
        except Exception as log_err:
            print(f"[日志记录失败] {log_err}")
        return success(msg="分类更新成功")
    except Exception as e:
        db.rollback()
        print(f"[修改分类异常] {e}")
        return error(msg=f"更新失败：{str(e)}", code=500)


@qa_bp.route("/admin/categories/<int:c_id>", methods=["DELETE"])
@role_required(["admin"])
def admin_delete_category(c_id):
    """软删除分类"""
    db = get_db()
    try:
        cat = db.query_one("SELECT name FROM categories WHERE id=%s AND deleted_at IS NULL", (c_id,))
        if not cat:
            return error(msg="分类不存在或已删除", code=404)
        # 检查引用
        used = db.query_one("SELECT id FROM contents WHERE category_id = %s LIMIT 1", (c_id,))
        if used:
            return error(msg="该分类下存在内容，无法删除", code=409)
        used_q = db.query_one("SELECT id FROM questions WHERE category_id = %s LIMIT 1", (c_id,))
        if used_q:
            return error(msg="该分类下存在问答，无法删除", code=409)
        db.execute("UPDATE categories SET deleted_at = NOW() WHERE id = %s", (c_id,))
        db.commit()
        # 记录操作日志
        try:
            user = get_current_user()
            user_id = user["id"] if user else 1
            log_operation(
                user_id=user_id,
                action="删除分类",
                target_type="category",
                target_id=c_id,
                detail=f"删除分类：{cat['name']}（ID={c_id}）"
            )
        except Exception as log_err:
            print(f"[日志记录失败] {log_err}")
        return success(msg="分类已删除（可恢复）")
    except Exception as e:
        db.rollback()
        print(f"[删除分类异常] {e}")
        return error(msg=f"删除失败：{str(e)}", code=500)


@qa_bp.route("/admin/categories/<int:c_id>/restore", methods=["PUT"])
@role_required(["admin"])
def admin_restore_category(c_id):
    """恢复已删除的分类"""
    db = get_db()
    try:
        cat = db.query_one("SELECT name FROM categories WHERE id=%s AND deleted_at IS NOT NULL", (c_id,))
        if not cat:
            return error(msg="分类不存在或未被删除", code=404)
        exist = db.query_one("SELECT id FROM categories WHERE name = %s AND deleted_at IS NULL", (cat["name"],))
        if exist:
            return error(msg=f"已存在同名分类「{cat['name']}」，请先修改名称再恢复", code=409)
        db.execute("UPDATE categories SET deleted_at = NULL WHERE id = %s", (c_id,))
        db.commit()
        # 记录操作日志
        try:
            user = get_current_user()
            user_id = user["id"] if user else 1
            log_operation(
                user_id=user_id,
                action="恢复分类",
                target_type="category",
                target_id=c_id,
                detail=f"恢复分类：{cat['name']}（ID={c_id}）"
            )
        except Exception as log_err:
            print(f"[日志记录失败] {log_err}")
        return success(msg="分类已恢复")
    except Exception as e:
        db.rollback()
        print(f"[恢复分类异常] {e}")
        return error(msg=f"恢复失败：{str(e)}", code=500)


@qa_bp.route("/admin/category-logs", methods=["GET"])
@role_required(["admin"])
def admin_get_category_logs():
    """获取分类操作日志（仅管理员）"""
    try:
        db = get_db()
        rows = db.query(
            """SELECT l.*, u.username 
               FROM logs l 
               LEFT JOIN users u ON l.user_id = u.id 
               WHERE l.target_type = 'category' 
               ORDER BY l.created_at DESC 
               LIMIT 50"""
        )
        return success(data=rows)
    except Exception as e:
        print(f"[获取日志异常] {e}")
        return success(data=[])


# ===================== 【页面渲染路由 - 使用 /page/ 前缀】 =====================

@qa_bp.route("/page/list", methods=["GET"])
def render_qa_list():
    """问答广场页面（HTML）"""
    db = get_db()
    categories = db.query(
        "SELECT id, name FROM categories WHERE status = 'active' AND deleted_at IS NULL ORDER BY sort_order DESC, id"
    )
    return render_template("qa_list.html", categories=categories)


@qa_bp.route("/page/detail/<int:question_id>", methods=["GET"])
def render_qa_detail(question_id):
    """问答详情页面（HTML）"""
    return render_template("qa_detail.html", question_id=question_id)