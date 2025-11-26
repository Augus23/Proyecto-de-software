from flask import jsonify, session as flask_session
from . import bp


@bp.get("/me")
def get_current_user():
    """Obtiene el usuario público actual desde la sesión.

    Lee public_user_id de la sesión Flask y consulta la DB para verificar
    que el usuario existe y es un usuario público válido.

    Returns:
        Response: JSON con datos del usuario (id, email, name, avatar)
        o error 401/404 si no hay sesión o usuario inválido.
    """
    from src.core.database import db
    from src.core.auth.user import User

    user_id = flask_session.get("public_user_id")

    if not user_id:
        return jsonify({"error": "No autenticado"}), 401

    user = db.session.query(User).filter_by(id=user_id).first()

    if not user or not user.is_public_user():
        return jsonify({"error": "Usuario no encontrado"}), 404

    return jsonify(
        {
            "id": user.id,
            "email": user.email,
            "name": user.name,
            "avatar": user.avatar,
        }
    )


@bp.post("/logout")
def logout():
    """Cierra la sesión del usuario público.

    Elimina public_user_id de la sesión Flask para cerrar la sesión
    del usuario autenticado.

    Returns:
        Response: JSON con mensaje de confirmación y código 200.
    """
    flask_session.pop("public_user_id", None)
    return jsonify({"message": "Sesión cerrada"}), 200
