"""
=============================================================================
体育健身指导平台 - 操作日志记录工具
=============================================================================
提供 log_operation() 函数，将管理员操作记录写入 logs 表。

使用示例：
    from utils.logger import log_operation

    # 记录内容发布操作
    log_operation(
        user_id=1,
        action="发布内容",
        target_type="content",
        target_id=42,
        detail="发布了健身教程《引体向上入门》",
    )

    # 记录用户管理操作
    log_operation(
        user_id=1,
        action="冻结用户",
        target_type="user",
        target_id=10,
        detail="因违规发言冻结用户 zhangsan 的账户",
    )
=============================================================================
"""

from flask import request, current_app


# def log_operation(user_id, action, target_type, target_id=None, detail=""):
#     """
#     记录一条操作日志到 logs 表

#     参数:
#       user_id    (int): 操作人ID（管理员ID）
#       action     (str): 操作类型，如 "发布内容"、"删除问答"、"冻结用户"、"审核留言"
#       target_type(str): 操作目标类型，如 "content"、"user"、"question"、"message"
#       target_id  (int): 操作目标ID（可选，如删除操作的目标记录ID）
#       detail     (str): 操作详情描述（可选）

#     返回:
#       bool: True=记录成功, False=记录失败（仅记录错误日志，不影响主业务）

#     注意:
#       1. 本函数内部捕获所有异常，确保日志记录失败不影响主业务流程
#       2. IP 地址自动从 Flask request 对象获取
#       3. 需要在 Flask 请求上下文中调用（即 @app.route 或被其调用的函数内）
#     """
#     try:
#         # --- 获取客户端 IP ---
#         ip_address = _get_client_ip()

#         # --- 获取数据库连接 ---
#         from app.models.db import get_db
#         db = get_db()

#         # --- 参数化写入（防 SQL 注入）---
#         sql = """
#             INSERT INTO logs (user_id, action, target_type, target_id, detail, ip_address, created_at)
#             VALUES (%s, %s, %s, %s, %s, %s, NOW())
#         """
#         db.execute(sql, (user_id, action, target_type, target_id, detail, ip_address))
#         db.commit()

#         # 控制台输出成功信息（便于调试）
#         print(f"[日志记录成功] user_id={user_id}, action={action}, target_type={target_type}, target_id={target_id}")

#         return True

#     except Exception as e:
#         # 日志记录失败不应影响主业务，输出错误信息到控制台和日志文件
#         error_msg = f"[日志记录失败] user_id={user_id}, action={action}, error={e}"
#         print(error_msg)  # 控制台输出，便于实时调试
#         current_app.logger.error(error_msg)
#         return False

# ... 原有代码 ...

def log_operation(user_id, action, target_type, target_id=None, detail=""):
    try:
        ip_address = _get_client_ip()
        from app.models.db import get_db
        db = get_db()
        sql = """
            INSERT INTO logs (user_id, action, target_type, target_id, detail, ip_address, created_at)
            VALUES (%s, %s, %s, %s, %s, %s, NOW())
        """
        db.execute(sql, (user_id, action, target_type, target_id, detail, ip_address))
        db.commit()
        print(f"[日志记录成功] user_id={user_id}, action={action}")
        return True
    except Exception as e:
        error_msg = f"[日志记录失败] user_id={user_id}, action={action}, error={e}"
        print(error_msg)
        current_app.logger.error(error_msg)
        return False

# _get_client_ip 保持不变
def _get_client_ip():
    """
    获取客户端的真实 IP 地址

    考虑了反向代理的情况（优先从 X-Forwarded-For 和 X-Real-Ip 头获取）

    返回:
      str: IP 地址字符串，如 "192.168.1.100"
    """
    # 优先从代理头获取
    if request.headers.get("X-Forwarded-For"):
        # X-Forwarded-For 可能包含多个 IP，取第一个
        return request.headers["X-Forwarded-For"].split(",")[0].strip()

    if request.headers.get("X-Real-Ip"):
        return request.headers["X-Real-Ip"].strip()

    # 兜底：从 Flask request 获取
    return request.remote_addr or "0.0.0.0"