"""
=============================================================================
体育健身指导平台 - 工具包
=============================================================================
本包提供团队共用的工具函数，包括：
  - response  : 统一 JSON 返回格式
  - auth      : 登录验证与权限控制装饰器
  - upload    : 文件上传与校验
  - logger    : 操作日志记录

使用方式：
    from utils.response import success, error
    from utils.auth import login_required, role_required, get_current_user
    from utils.upload import upload_file
    from utils.logger import log_operation
=============================================================================
"""
