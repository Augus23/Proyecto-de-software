from flask import Blueprint, render_template
from src.web.handlers.auth import has_permission

bp = Blueprint('admin', __name__, url_prefix='/admin')

@bp.get('/')
@has_permission(permiso_code='admin_index')
def admin_index():
    return render_template('admin.html')
