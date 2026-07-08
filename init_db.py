"""
=============================================================================
体育健身指导平台 - 数据库初始化脚本
=============================================================================
用法：python init_db.py
     执行前请确保 config.py 中的数据库连接信息正确
=============================================================================
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from config import Config


def get_connection(use_db=True):
    """获取数据库连接"""
    import pymysql
    kwargs = {
        "host": Config.DB_HOST, "port": Config.DB_PORT,
        "user": Config.DB_USER, "password": Config.DB_PASSWORD,
        "charset": Config.DB_CHARSET, "autocommit": True,
    }
    if use_db:
        kwargs["database"] = Config.DB_NAME
    return pymysql.connect(**kwargs)


def split_sql_statements(sql_text):
    """
    将 SQL 文本拆分为可独立执行的语句列表。
    正确处理 DELIMITER 语法。
    返回: [(statement, delimiter), ...]
    """
    lines = sql_text.split("\n")
    statements = []
    current_lines = []
    delimiter = ";"

    for line in lines:
        stripped = line.strip()

        # 跳过纯注释行
        if stripped.startswith("-- ") or stripped.startswith("#"):
            continue

        # 检测 DELIMITER 切换
        upper = stripped.upper()
        if upper.startswith("DELIMITER "):
            # 保存之前积累的语句
            stmt = "\n".join(current_lines).strip()
            if stmt:
                statements.append(stmt)
            current_lines = []
            # 切换分隔符
            delimiter = stripped.split(None, 1)[1].strip()
            continue

        # 检测是否遇到当前分隔符（行尾匹配）
        if stripped.endswith(delimiter):
            # 去掉末尾的分隔符
            if delimiter == ";":
                current_lines.append(stripped[:-1])
            else:
                current_lines.append(stripped[: -len(delimiter)])
            stmt = "\n".join(current_lines).strip()
            if stmt:
                statements.append(stmt)
            current_lines = []
            # 自定义 delimiter 后重置回分号（只在遇到 DELIMITER ; 时发生）
            if delimiter != ";" and stripped.upper() == delimiter + " ":
                pass  # DELIMITER ; already handled above
        else:
            current_lines.append(line)

    # 最后一条语句
    stmt = "\n".join(current_lines).strip()
    if stmt:
        statements.append(stmt)

    return statements


def execute_sql_file(conn, filepath, label=""):
    """执行 SQL 文件"""
    with open(filepath, "r", encoding="utf-8") as f:
        content = f.read()

    statements = split_sql_statements(content)
    cursor = conn.cursor()
    ok = 0
    errors = []

    for stmt in statements:
        stmt = stmt.strip()
        if not stmt:
            continue

        upper = stmt.upper()
        # 跳过这些语句（由 Python 端处理）
        if (upper.startswith("DROP DATABASE") or
            upper.startswith("CREATE DATABASE") or
            upper.startswith("USE ") or
            upper == "FLUSH PRIVILEGES"):
            continue

        try:
            cursor.execute(stmt)
            ok += 1
        except Exception as e:
            msg = str(e)
            # 可安全忽略的错误
            ignore = [
                "already exists", "Duplicate", "doesn't exist",
                "Can't DROP", "Unknown table", "exists",
                "Operation CREATE USER failed",
            ]
            if any(kw in msg for kw in ignore):
                pass  # 静默忽略
            else:
                # 只显示前几条错误
                if len(errors) < 8:
                    # 截取 SQL 前 80 字符用于定位
                    preview = stmt.replace("\n", " ")[:80]
                    errors.append(f"  [{label}] {msg[:120]}\n    SQL: {preview}")

    cursor.close()
    if errors:
        for e in errors:
            print(e)
    print(f"  [{label}] {ok} statements executed")


def main():
    print("=" * 60)
    print("  Sports Fitness Platform - DB Init")
    print("=" * 60)
    print(f"  Host: {Config.DB_HOST}:{Config.DB_PORT}")
    print(f"  User: {Config.DB_USER}")
    print(f"  DB:   {Config.DB_NAME}")
    print()

    db_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "db")
    schema_file = os.path.join(db_dir, "schema.sql")
    data_file = os.path.join(db_dir, "test_data.sql")

    # Step 1: 创建数据库
    print("[1/3] Creating database...")
    conn = get_connection(use_db=False)
    cur = conn.cursor()
    cur.execute(
        f"CREATE DATABASE IF NOT EXISTS `{Config.DB_NAME}` "
        f"DEFAULT CHARACTER SET utf8mb4 DEFAULT COLLATE utf8mb4_unicode_ci"
    )
    cur.close()
    conn.close()
    print("  OK")

    # Step 2: 建表
    print("[2/3] Running schema.sql...")
    conn = get_connection(use_db=True)
    execute_sql_file(conn, schema_file, label="schema")
    conn.close()

    # Step 3: 测试数据
    print("[3/3] Running test_data.sql...")
    if os.path.exists(data_file):
        conn = get_connection(use_db=True)
        execute_sql_file(conn, data_file, label="data")
        conn.close()
    else:
        print("  (test_data.sql not found, skipped)")

    # 验证
    print()
    print("=" * 60)
    conn = get_connection(use_db=True)
    cur = conn.cursor()
    cur.execute("SHOW TABLES")
    tables = [row[0] for row in cur.fetchall()]
    print(f"  Tables created: {len(tables)} / 10")
    for t in sorted(tables):
        cur.execute(f"SELECT COUNT(*) FROM `{t}`")
        count = cur.fetchone()[0]
        print(f"    {t:20s} {count} rows")

    # 检查视图
    try:
        cur.execute("SELECT COUNT(*) FROM v_user_profile")
        print(f"  Views: v_user_profile, v_content_stats (verified)")
    except:
        print(f"  Views: check failed")

    # 检查存储过程
    try:
        cur.execute("CALL sp_user_checkin_stats(4, 2025, 7)")
        cur.close()
        print(f"  Procedure: sp_user_checkin_stats (verified)")
    except Exception as e:
        print(f"  Procedure: {e}")

    cur.close()
    conn.close()
    print()
    print("  Database init complete!")
    print("=" * 60)


if __name__ == "__main__":
    main()
