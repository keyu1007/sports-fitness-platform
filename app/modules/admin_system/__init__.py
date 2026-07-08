from flask import Blueprint

admin_system_bp = Blueprint(
    "admin_system",
    __name__,
    template_folder="templates"
)