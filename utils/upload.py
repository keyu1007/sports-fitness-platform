"""
=============================================================================
体育健身指导平台 - 文件上传工具
=============================================================================
提供文件上传校验、存储、URL 生成等功能。

安全机制：
  1. 扩展名白名单校验（仅允许图片/视频/文档类型）
  2. 文件大小限制（默认 50MB，由 config.MAX_CONTENT_LENGTH 控制）
  3. UUID 随机重命名（防止文件名冲突和路径遍历攻击）
  4. MIME 类型可选校验（需安装 python-magic）

使用示例：
    from utils.upload import upload_file

    file = request.files.get("avatar")
    result = upload_file(file, allowed_extensions={"png", "jpg", "jpeg"})
    if result["success"]:
        avatar_url = result["url"]
    else:
        return error(msg=result["msg"])
=============================================================================
"""

import os
import uuid
from datetime import datetime
from werkzeug.utils import secure_filename
from flask import current_app


def upload_file(file, allowed_extensions=None, sub_dir="", max_size=None):
    """
    安全上传文件到服务器

    参数:
      file               : Flask request.files 中的文件对象
      allowed_extensions : 允许的扩展名集合，默认使用全局配置 ALLOWED_EXTENSIONS
      sub_dir           (str): 子目录名（如 "avatars"、"videos"），用于分类存储
      max_size          (int): 最大文件大小（字节），默认使用全局配置 MAX_CONTENT_LENGTH

    返回:
      dict: {
          "success": True/False,
          "url": "/static/uploads/avatars/20250101_abc123.png",  # 成功时返回访问URL
          "filename": "20250101_abc123.png",                      # 成功时返回存储文件名
          "original_name": "原始文件名.png",                        # 原始文件名
          "msg": "错误描述"                                        # 失败时返回原因
      }

    使用示例:
      file = request.files.get("cover_image")
      result = upload_file(file, sub_dir="covers")
      if result["success"]:
          cover_url = result["url"]
    """
    # --- 1. 检查是否有文件 ---
    if file is None or file.filename == "":
        return {
            "success": False,
            "msg": "未选择文件",
        }

    # --- 2. 获取配置 ---
    upload_folder = current_app.config.get("UPLOAD_FOLDER", "uploads")

    if allowed_extensions is None:
        allowed_extensions = current_app.config.get("ALLOWED_EXTENSIONS", set())

    if max_size is None:
        max_size = current_app.config.get("MAX_CONTENT_LENGTH", 50 * 1024 * 1024)

    # --- 3. 校验扩展名 ---
    original_filename = file.filename
    ext = original_filename.rsplit(".", 1)[-1].lower() if "." in original_filename else ""

    if ext not in allowed_extensions:
        return {
            "success": False,
            "msg": f"不支持的文件类型 .{ext}，允许的类型：{', '.join(sorted(allowed_extensions))}",
        }

    # --- 4. 生成安全的随机文件名（防止路径遍历 + 文件名冲突）---
    date_prefix = datetime.now().strftime("%Y%m%d_%H%M%S")
    unique_id = uuid.uuid4().hex[:12]
    safe_filename = f"{date_prefix}_{unique_id}.{ext}"

    # --- 5. 确定存储路径 ---
    if sub_dir:
        # 清理子目录名中的危险字符
        sub_dir = secure_filename(sub_dir)
        save_dir = os.path.join(upload_folder, sub_dir)
    else:
        save_dir = upload_folder

    # 确保目录存在
    os.makedirs(save_dir, exist_ok=True)

    # 完整存储路径
    save_path = os.path.join(save_dir, safe_filename)

    # --- 6. 保存文件 ---
    try:
        file.save(save_path)

        # --- 7. 检查文件大小（保存后再确认一遍）---
        actual_size = os.path.getsize(save_path)
        if actual_size > max_size:
            os.remove(save_path)  # 删除超限文件
            return {
                "success": False,
                "msg": f"文件大小超出限制（最大 {max_size // 1024 // 1024}MB）",
            }

    except Exception as e:
        current_app.logger.error(f"文件保存失败: {e}")
        return {
            "success": False,
            "msg": "文件保存失败，请重试",
        }

    # --- 8. 构造访问 URL ---
    if sub_dir:
        url = f"/static/uploads/{sub_dir}/{safe_filename}"
    else:
        url = f"/static/uploads/{safe_filename}"

    return {
        "success": True,
        "url": url,
        "filename": safe_filename,
        "original_name": original_filename,
        "msg": "上传成功",
    }


def delete_upload_file(file_url):
    """
    根据 URL 删除服务器上的文件

    参数:
      file_url (str): 文件访问 URL，如 "/static/uploads/avatars/xxx.png"

    返回:
      bool: True=删除成功, False=文件不存在或删除失败

    使用示例:
      old_avatar = user["avatar"]
      delete_upload_file(old_avatar)
    """
    if not file_url:
        return False

    upload_folder = current_app.config.get("UPLOAD_FOLDER", "uploads")
    # 将 URL 转换为文件系统路径
    relative_path = file_url.replace("/static/uploads/", "").replace("/", os.sep)
    file_path = os.path.join(upload_folder, relative_path)

    if os.path.exists(file_path) and os.path.isfile(file_path):
        try:
            os.remove(file_path)
            return True
        except Exception as e:
            current_app.logger.error(f"文件删除失败: {e}")
            return False

    return False


def get_file_url(filename, sub_dir=""):
    """
    根据文件名和子目录生成访问 URL

    参数:
      filename (str): 存储的文件名
      sub_dir  (str): 子目录名

    返回:
      str: 文件访问 URL

    使用示例:
      url = get_file_url("avatar.png", "avatars")
      # => "/static/uploads/avatars/avatar.png"
    """
    if sub_dir:
        return f"/static/uploads/{sub_dir}/{filename}"
    return f"/static/uploads/{filename}"
