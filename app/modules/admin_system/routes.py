"""
=============================================================================
后台系统监管总路由
用户管理、问答审核、留言审核 全部ID从小到大正序排列（1、2、3……）
=============================================================================
"""
from flask import request, render_template
from app.modules.admin_system import admin_system_bp
from app.models.db import get_db
from utils.response import success, error, paginate
from utils.auth import hash_password
from utils.logger import log_operation

# ===================== 仪表盘首页 =====================
@admin_system_bp.route("/dashboard", methods=["GET"])
def dashboard():
    db = get_db()
    total_user = db.query_one("SELECT COUNT(*) cnt FROM users")["cnt"]
    coach_cnt = db.query_one("SELECT COUNT(*) cnt FROM users WHERE role='coach'")["cnt"]
    admin_cnt = db.query_one("SELECT COUNT(*) cnt FROM users WHERE role='admin'")["cnt"]
    normal_user = db.query_one("SELECT COUNT(*) cnt FROM users WHERE role='user'")["cnt"]
    freeze_cnt = db.query_one("SELECT COUNT(*) cnt FROM users WHERE status='frozen'")["cnt"]

    qa_total = db.query_one("SELECT COUNT(*) cnt FROM questions")["cnt"]
    qa_del = db.query_one("SELECT COUNT(*) cnt FROM questions WHERE status='deleted'")["cnt"]

    msg_total = db.query_one("SELECT COUNT(*) cnt FROM messages")["cnt"]
    msg_pending = db.query_one("SELECT COUNT(*) cnt FROM messages WHERE status IS NULL OR status=''")["cnt"]
    msg_approved = db.query_one("SELECT COUNT(*) cnt FROM messages WHERE status='approved'")["cnt"]
    msg_reject = db.query_one("SELECT COUNT(*) cnt FROM messages WHERE status='rejected'")["cnt"]

    stat = {
        "total_user": total_user,
        "coach_cnt": coach_cnt,
        "admin_cnt": admin_cnt,
        "normal_user": normal_user,
        "freeze_cnt": freeze_cnt,
        "qa_total": qa_total,
        "qa_del": qa_del,
        "msg_total": msg_total,
        "msg_pending": msg_pending,
        "msg_approved": msg_approved,
        "msg_reject": msg_reject
    }
    return render_template("admin/dashboard.html", stat=stat)

# ===================== 用户管理【ID 正序 ASC】 =====================
@admin_system_bp.route("/users", methods=["GET"])
def get_user_list():
    db = get_db()
    page = int(request.args.get("page", 1))
    page_size = int(request.args.get("page_size", 10))
    username = request.args.get("username", "")
    role = request.args.get("role", "")
    status = request.args.get("status", "")

    conditions = []
    params = []
    if username:
        conditions.append("username LIKE %s")
        params.append(f"%{username}%")
    if role:
        conditions.append("role = %s")
        params.append(role)
    if status:
        conditions.append("status = %s")
        params.append(status)

    where_sql = "WHERE " + " AND ".join(conditions) if conditions else ""
    count_sql = f"SELECT COUNT(*) AS total FROM users {where_sql}"
    total = db.query_one(count_sql, params)["total"]

    data_sql = f"""
    SELECT id,username,email,phone,real_name,gender,age,height,weight,fitness_goal,role,status,avatar,created_at
    FROM users {where_sql} ORDER BY id ASC LIMIT %s OFFSET %s
    """
    params.extend([page_size, (page - 1) * page_size])
    items = db.query(data_sql, params)
    page_data = paginate(page, page_size, total, items)
    return success(data=page_data)

@admin_system_bp.route("/users/<int:uid>/freeze", methods=["PUT"])
def freeze_user(uid):
    db = get_db()
    user_info = db.query_one("SELECT role FROM users WHERE id=%s", (uid,))
    if not user_info:
        return error(msg="用户不存在")
    if user_info["role"] == "admin":
        return error(msg="禁止冻结超级管理员账号")
    db.execute("UPDATE users SET status='frozen' WHERE id=%s", (uid,))
    db.commit()
    log_operation(user_id=0, action="冻结用户", target_type="user", target_id=uid, detail=f"后台冻结ID:{uid}用户")
    return success(msg="操作成功")

@admin_system_bp.route("/users/<int:uid>/unfreeze", methods=["PUT"])
def unfreeze_user(uid):
    db = get_db()
    if not db.query_one("SELECT id FROM users WHERE id=%s", (uid,)):
        return error(msg="用户不存在")
    db.execute("UPDATE users SET status='active' WHERE id=%s", (uid,))
    db.commit()
    log_operation(user_id=0, action="解冻用户", target_type="user", target_id=uid, detail=f"后台解冻ID:{uid}用户")
    return success(msg="操作成功")

@admin_system_bp.route("/users/<int:uid>/password", methods=["PUT"])
def reset_user_pwd(uid):
    db = get_db()
    if not db.query_one("SELECT id FROM users WHERE id=%s", (uid,)):
        return error(msg="用户不存在")
    new_pwd = hash_password("123456")
    db.execute("UPDATE users SET password=%s WHERE id=%s", (new_pwd, uid))
    db.commit()
    log_operation(user_id=0, action="重置密码", target_type="user", target_id=uid, detail=f"重置ID:{uid}密码为123456")
    return success(msg="密码已重置为123456")

@admin_system_bp.route("/users/<int:uid>/role", methods=["PUT"])
def assign_user_role(uid):
    req = request.get_json()
    new_role = req.get("role")
    if new_role not in ["admin", "coach", "user"]:
        return error(msg="角色非法")
    db = get_db()
    db.execute("UPDATE users SET role=%s WHERE id=%s", (new_role, uid))
    db.commit()
    log_operation(user_id=0, action="修改角色", target_type="user", target_id=uid, detail=f"将ID:{uid}角色改为{new_role}")
    return success(msg="角色修改成功")

@admin_system_bp.route("/users/page", methods=["GET"])
def users_page():
    return render_template("admin/user.html")

# ===================== 问答审核【置顶优先，同优先级ID正序】 =====================
@admin_system_bp.route("/questions", methods=["GET"])
def get_question_list():
    db = get_db()
    page = int(request.args.get("page", 1))
    page_size = int(request.args.get("page_size", 10))
    conditions = ["status != 'deleted'"]
    params = []
    where_sql = "WHERE " + " AND ".join(conditions)

    count_sql = f"SELECT COUNT(*) AS total FROM questions {where_sql}"
    total = db.query_one(count_sql, params)["total"]

    data_sql = f"""
    SELECT id, title, is_top, status, created_at
    FROM questions {where_sql}
    ORDER BY is_top DESC, id ASC LIMIT %s OFFSET %s
    """
    params.extend([page_size, (page - 1) * page_size])
    items = db.query(data_sql, params)
    page_data = paginate(page, page_size, total, items)
    return success(data=page_data)

@admin_system_bp.route("/questions/<int:qid>", methods=["DELETE"])
def delete_question(qid):
    db = get_db()
    if not db.query_one("SELECT id FROM questions WHERE id=%s", (qid,)):
        return error(msg="问答不存在")
    db.execute("UPDATE questions SET status='deleted' WHERE id=%s", (qid,))
    db.commit()
    log_operation(user_id=0, action="删除问答", target_type="question", target_id=qid, detail=f"删除ID:{qid}问答")
    return success(msg="已标记删除")

@admin_system_bp.route("/questions/<int:qid>/top", methods=["PUT"])
def top_question(qid):
    db = get_db()
    db.execute("UPDATE questions SET is_top=1 WHERE id=%s", (qid,))
    db.commit()
    return success(msg="置顶成功")

@admin_system_bp.route("/questions/<int:qid>/untop", methods=["PUT"])
def untop_question(qid):
    db = get_db()
    db.execute("UPDATE questions SET is_top=0 WHERE id=%s", (qid,))
    db.commit()
    return success(msg="取消置顶成功")

@admin_system_bp.route("/questions/page", methods=["GET"])
def questions_page():
    return render_template("admin/qa.html")

# ===================== 留言审核【ID 正序 ASC】 =====================
@admin_system_bp.route("/messages", methods=["GET"])
def get_message_list():
    db = get_db()
    page = int(request.args.get("page", 1))
    page_size = int(request.args.get("page_size", 10))
    status = request.args.get("status", "")
    cond = []
    params = []
    if status:
        cond.append("status=%s")
        params.append(status)
    where = "WHERE " + " AND ".join(cond) if cond else ""
    count_sql = f"SELECT COUNT(*) total FROM messages {where}"
    total = db.query_one(count_sql, params)["total"]
    list_sql = f"SELECT * FROM messages {where} ORDER BY id ASC LIMIT %s OFFSET %s"
    params.extend([page_size, (page-1)*page_size])
    items = db.query(list_sql, params)
    return success(data=paginate(page, page_size, total, items))

@admin_system_bp.route("/messages/<int:mid>/approve", methods=["PUT"])
def approve_msg(mid):
    db = get_db()
    db.execute("UPDATE messages SET status='approved' WHERE id=%s", (mid,))
    db.commit()
    return success(msg="审核通过")

@admin_system_bp.route("/messages/<int:mid>/reject", methods=["PUT"])
def reject_msg(mid):
    db = get_db()
    db.execute("UPDATE messages SET status='rejected' WHERE id=%s", (mid,))
    db.commit()
    return success(msg="已驳回")

@admin_system_bp.route("/messages/<int:mid>/reply", methods=["PUT"])
def reply_msg(mid):
    req = request.get_json()
    reply = req.get("reply_content", "").strip()
    if not reply:
        return error(msg="回复内容不能为空")
    db = get_db()
    db.execute("UPDATE messages SET reply_content=%s,status='approved' WHERE id=%s", (reply, mid))
    db.commit()
    return success(msg="回复提交成功")

@admin_system_bp.route("/messages/page", methods=["GET"])
def messages_page():
    return render_template("admin/message.html")

# 自检接口
@admin_system_bp.route("/status", methods=["GET"])
def status():
    return success(data={"module":"后台管理模块","status":"正常运行"})