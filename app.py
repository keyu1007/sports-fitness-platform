"""
=============================================================================
体育健身指导平台 - Flask 主入口
=============================================================================
启动方式：
    python app.py

或指定环境：
    set FLASK_ENV=production && python app.py      (Windows)
    FLASK_ENV=production python app.py              (Linux/Mac)
=============================================================================
"""

import os
from app import create_app

# ---------------------------------------------------------------
# 根据环境变量创建应用实例
# ---------------------------------------------------------------
# 环境变量 FLASK_ENV 可选值：development | production | testing
env = os.environ.get("FLASK_ENV", "development")
app = create_app(env)


# ---------------------------------------------------------------
# 程序入口
# ---------------------------------------------------------------
if __name__ == "__main__":
    # 输出启动信息
    print("=" * 60)
    print("  Sports Fitness Guidance Platform  v1.0.0")
    print(f"  Environment: {env}")
    print(f"  URL: http://127.0.0.1:5000")
    print(f"  Debug: {app.config['DEBUG']}")
    print("=" * 60)

    # 启动 Flask 开发服务器
    # host="0.0.0.0" 表示允许局域网内其他设备访问
    # debug 模式会在代码变更时自动重启
    app.run(
        host="0.0.0.0",
        port=5000,
        debug=app.config["DEBUG"],
    )
