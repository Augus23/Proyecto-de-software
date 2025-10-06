from flask import Blueprint, redirect, render_template, request, session, url_for
from src.web.handlers.auth import has_permission
from src.web.handlers.auth import login_required
from src.core import board

bp = Blueprint('flags', __name__, url_prefix='/flags')

@bp.get('/')
@login_required
@has_permission(permiso_code='admin_index')
def flags_index():
    flags = board.list_flags()
    return render_template('flags.html', flags=flags)

@bp.post('/toggle_flag/<int:flag_id>')
@login_required
@has_permission(permiso_code='admin_index')
def toggle_flag(flag_id):
    flag = board.get_flag_by_id(flag_id)
    flag.value = not flag.value
    flag.updated_by_id = session.get("user_id")
    flag.message = request.form.get("message", "").strip() if flag.value else ""    
    board.update_flag(flag)
    return redirect(url_for('flags.flags_index'))
