"""
=============================================================================
模块：后台-留言与日志查询（admin_log）- 路由定义
=============================================================================
负责人：角色7
涉及数据表：messages, logs

API 路由列表：
  POST /api/admin/log/messages         → 前台用户发表留言
  GET  /api/admin/log/messages         → 后台留言列表查询
  GET  /api/admin/log/logs             → 操作日志查询（按时间/操作人/操作类型筛选）
=============================================================================
"""

# app/modules/admin_log/routes.py
from flask import Blueprint, request, render_template, session
from app.models.db import get_db
from utils.response import success, error
from utils.auth import login_required, role_required, get_current_user
from utils.logger import log_operation
from datetime import datetime

# 蓝图定义（不要修改蓝图名称）
admin_log_bp = Blueprint('admin_log', __name__, url_prefix='/api/admin/log')


# ============================================
# 页面路由
# ============================================

@admin_log_bp.route('/messages', methods=['GET'])
@login_required
@role_required(['admin'])
def messages_page():
    """留言管理页面"""
    return render_template('admin_log_messages.html')


@admin_log_bp.route('/logs', methods=['GET'])
@login_required
@role_required(['admin'])
def logs_page():
    """日志查询页面"""
    return render_template('admin_log_logs.html')


# ============================================
# 1. 用户发表留言（前台功能，不需要管理员权限）
# ============================================

@admin_log_bp.route('/messages', methods=['POST'])
@login_required
def post_message():
    """
    用户发表留言
    请求体: {"content": "留言内容"}
    """
    try:
        data = request.get_json()
        if not data:
            return error(msg="请求数据不能为空", code=400)

        content = data.get('content', '').strip()
        if not content:
            return error(msg="留言内容不能为空", code=400)

        if len(content) > 500:
            return error(msg="留言内容不能超过500字", code=400)

        user = get_current_user()
        db = get_db()

        # 插入留言，初始状态为待审核
        message_id = db.insert(
            """
            INSERT INTO messages (user_id, content, status, created_at)
            VALUES (%s, %s, 'pending', NOW())
            """,
            (user['id'], content)
        )
        db.commit()

        # 记录操作日志（用户自己发表留言不需要记录到操作日志）
        return success(
            data={"message_id": message_id},
            msg="留言发表成功，等待审核"
        )

    except Exception as e:
        db.rollback() if 'db' in locals() else None
        return error(msg=f"发表留言失败: {str(e)}", code=500)


# ============================================
# 2. 后台留言管理（管理员权限）
# ============================================

@admin_log_bp.route('/messages', methods=['GET'])
@login_required
@role_required(['admin'])
def get_messages():
    """
    留言列表查询（支持多条件筛选）
    参数:
        - status: pending/approved/rejected (可选)
        - user_id: 用户ID (可选)
        - keyword: 内容关键词 (可选)
        - page: 页码，默认1
        - page_size: 每页数量，默认20
    """
    try:
        user = get_current_user()
        db = get_db()

        # 获取查询参数
        status = request.args.get('status')
        user_id = request.args.get('user_id')
        keyword = request.args.get('keyword', '').strip()
        page = int(request.args.get('page', 1))
        page_size = int(request.args.get('page_size', 20))
        offset = (page - 1) * page_size

        # 构建查询条件
        conditions = []
        params = []

        if status:
            conditions.append("m.status = %s")
            params.append(status)

        if user_id:
            conditions.append("m.user_id = %s")
            params.append(user_id)

        if keyword:
            conditions.append("m.content LIKE %s")
            params.append(f"%{keyword}%")

        where_clause = " AND ".join(conditions) if conditions else "1=1"

        # 查询总数
        count_sql = f"""
            SELECT COUNT(*) as total
            FROM messages m
            WHERE {where_clause}
        """
        total_result = db.query_one(count_sql, tuple(params))
        total = total_result['total'] if total_result else 0

        # 查询列表
        list_sql = f"""
            SELECT 
                m.id,
                m.user_id,
                m.content,
                m.status,
                m.reply_content,
                m.replied_by,
                m.replied_at,
                m.created_at,
                m.updated_at,
                u.username,
                u.avatar
            FROM messages m
            JOIN users u ON m.user_id = u.id
            WHERE {where_clause}
            ORDER BY 
                CASE WHEN m.status = 'pending' THEN 0 ELSE 1 END,
                m.created_at DESC
            LIMIT %s OFFSET %s
        """
        params_for_list = params + [page_size, offset]
        messages = db.query(list_sql, tuple(params_for_list))

        # 获取回复人信息
        for msg in messages:
            if msg.get('replied_by'):
                replier = db.query_one(
                    "SELECT username FROM users WHERE id = %s",
                    (msg['replied_by'],)
                )
                msg['replier_name'] = replier['username'] if replier else None
            else:
                msg['replier_name'] = None

        return success(data={
            "list": messages,
            "pagination": {
                "page": page,
                "page_size": page_size,
                "total": total,
                "total_pages": (total + page_size - 1) // page_size
            }
        })

    except Exception as e:
        return error(msg=f"查询留言列表失败: {str(e)}", code=500)


@admin_log_bp.route('/messages/<int:message_id>/approve', methods=['PUT'])
@login_required
@role_required(['admin'])
def approve_message(message_id):
    """
    审核留言（通过/驳回/回复）
    请求体: {"action": "approved", "reply_content": "回复内容（可选）"}
    """
    try:
        data = request.get_json()
        if not data:
            return error(msg="请求数据不能为空", code=400)

        action = data.get('action')
        if action not in ['approved', 'rejected']:
            return error(msg="action 必须是 approved 或 rejected", code=400)

        reply_content = data.get('reply_content', '').strip()
        if action == 'approved' and reply_content:
            if len(reply_content) > 500:
                return error(msg="回复内容不能超过500字", code=400)

        user = get_current_user()
        db = get_db()

        # 检查留言是否存在且处于待审核状态
        message = db.query_one(
            "SELECT id, user_id, content, status FROM messages WHERE id = %s",
            (message_id,)
        )
        if not message:
            return error(msg="留言不存在", code=404)

        if message['status'] != 'pending':
            return error(msg=f"该留言已审核，当前状态: {message['status']}", code=400)

        # 更新留言状态
        if action == 'approved':
            if reply_content:
                db.execute(
                    """
                    UPDATE messages 
                    SET status = 'approved', 
                        reply_content = %s,
                        replied_by = %s,
                        replied_at = NOW(),
                        updated_at = NOW()
                    WHERE id = %s
                    """,
                    (reply_content, user['id'], message_id)
                )
            else:
                db.execute(
                    """
                    UPDATE messages 
                    SET status = 'approved', 
                        replied_by = %s,
                        replied_at = NOW(),
                        updated_at = NOW()
                    WHERE id = %s
                    """,
                    (user['id'], message_id)
                )
            msg_text = f"审核通过留言(ID={message_id})" + (f"，回复内容：{reply_content}" if reply_content else "")
        else:  # rejected
            db.execute(
                """
                UPDATE messages 
                SET status = 'rejected', 
                    updated_at = NOW()
                WHERE id = %s
                """,
                (message_id,)
            )
            msg_text = f"驳回留言(ID={message_id})"

        db.commit()

        # 记录操作日志
        log_operation(
            user_id=user['id'],
            action="审核留言",
            target_type="message",
            target_id=message_id,
            detail=msg_text
        )

        return success(msg=f"留言已{ '通过' if action == 'approved' else '驳回' }")

    except Exception as e:
        db.rollback() if 'db' in locals() else None
        return error(msg=f"审核留言失败: {str(e)}", code=500)


@admin_log_bp.route('/messages/<int:message_id>/reply', methods=['PUT'])
@login_required
@role_required(['admin'])
def reply_message(message_id):
    """
    管理员回复留言（仅对已通过的留言进行回复）
    请求体: {"reply_content": "回复内容"}
    """
    try:
        data = request.get_json()
        if not data:
            return error(msg="请求数据不能为空", code=400)

        reply_content = data.get('reply_content', '').strip()
        if not reply_content:
            return error(msg="回复内容不能为空", code=400)

        if len(reply_content) > 500:
            return error(msg="回复内容不能超过500字", code=400)

        user = get_current_user()
        db = get_db()

        # 检查留言是否存在且已通过审核
        message = db.query_one(
            "SELECT id, user_id, status FROM messages WHERE id = %s",
            (message_id,)
        )
        if not message:
            return error(msg="留言不存在", code=404)

        if message['status'] != 'approved':
            return error(msg=f"只有已通过的留言才能回复，当前状态: {message['status']}", code=400)

        # 更新回复内容
        db.execute(
            """
            UPDATE messages 
            SET reply_content = %s,
                replied_by = %s,
                replied_at = NOW(),
                updated_at = NOW()
            WHERE id = %s
            """,
            (reply_content, user['id'], message_id)
        )
        db.commit()

        # 记录操作日志
        log_operation(
            user_id=user['id'],
            action="回复留言",
            target_type="message",
            target_id=message_id,
            detail=f"回复留言(ID={message_id})：{reply_content}"
        )

        return success(msg="回复成功")

    except Exception as e:
        db.rollback() if 'db' in locals() else None
        return error(msg=f"回复留言失败: {str(e)}", code=500)


# ============================================
# 3. 操作日志查询（管理员权限）
# ============================================

@admin_log_bp.route('/logs', methods=['GET'])
@login_required
@role_required(['admin'])
def query_logs():
    """
    操作日志查询（多条件组合筛选）
    参数:
        - user_id: 操作人ID (可选)
        - action: 操作类型 (可选)
        - target_type: 目标类型 (可选)
        - start_date: 开始日期 YYYY-MM-DD (可选)
        - end_date: 结束日期 YYYY-MM-DD (可选)
        - page: 页码，默认1
        - page_size: 每页数量，默认20
    """
    try:
        db = get_db()
        conditions = []
        params = []

        # 获取查询参数
        user_id = request.args.get('user_id')
        action = request.args.get('action')
        target_type = request.args.get('target_type')
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        page = int(request.args.get('page', 1))
        page_size = int(request.args.get('page_size', 20))
        offset = (page - 1) * page_size

        # 构建条件（使用参数化查询防止SQL注入）
        if user_id:
            conditions.append("l.user_id = %s")
            params.append(user_id)

        if action:
            conditions.append("l.action = %s")
            params.append(action)

        if target_type:
            conditions.append("l.target_type = %s")
            params.append(target_type)

        if start_date:
            conditions.append("l.created_at >= %s")
            params.append(f"{start_date} 00:00:00")

        if end_date:
            conditions.append("l.created_at <= %s")
            params.append(f"{end_date} 23:59:59")

        where_clause = " AND ".join(conditions) if conditions else "1=1"

        # 查询总数
        count_sql = f"""
            SELECT COUNT(*) as total
            FROM logs l
            WHERE {where_clause}
        """
        total_result = db.query_one(count_sql, tuple(params))
        total = total_result['total'] if total_result else 0

        # 查询列表（关联用户表获取用户名）
        list_sql = f"""
            SELECT 
                l.id,
                l.user_id,
                l.action,
                l.target_type,
                l.target_id,
                l.detail,
                l.ip_address,
                l.created_at,
                u.username
            FROM logs l
            LEFT JOIN users u ON l.user_id = u.id
            WHERE {where_clause}
            ORDER BY l.created_at DESC
            LIMIT %s OFFSET %s
        """
        params_for_list = params + [page_size, offset]
        logs = db.query(list_sql, tuple(params_for_list))

        return success(data={
            "list": logs,
            "pagination": {
                "page": page,
                "page_size": page_size,
                "total": total,
                "total_pages": (total + page_size - 1) // page_size
            }
        })

    except Exception as e:
        return error(msg=f"查询操作日志失败: {str(e)}", code=500)


# ============================================
# 4. 获取筛选选项（供前端下拉框使用）
# ============================================

@admin_log_bp.route('/logs/filter-options', methods=['GET'])
@login_required
@role_required(['admin'])
def get_filter_options():
    """获取日志筛选的可选值"""
    try:
        db = get_db()

        # 获取所有操作类型
        actions = db.query("SELECT DISTINCT action FROM logs ORDER BY action")
        action_list = [row['action'] for row in actions]

        # 获取所有目标类型
        target_types = db.query("SELECT DISTINCT target_type FROM logs ORDER BY target_type")
        target_type_list = [row['target_type'] for row in target_types if row['target_type']]

        # 获取所有操作人
        users = db.query("""
            SELECT DISTINCT u.id, u.username 
            FROM logs l 
            JOIN users u ON l.user_id = u.id 
            ORDER BY u.username
        """)
        user_list = [{"id": row['id'], "username": row['username']} for row in users]

        return success(data={
            "actions": action_list,
            "target_types": target_type_list,
            "users": user_list
        })

    except Exception as e:
        return error(msg=f"获取筛选选项失败: {str(e)}", code=500)