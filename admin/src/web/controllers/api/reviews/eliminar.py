from flask import session, jsonify
from src.core import board
from src.web.controllers.api.reviews.listar import reviews_api
from src.web.controllers.api.auth.helpers import require_public_auth


def _json_error(code: str, message: str, http=400):
    return jsonify({"error": {"code": code, "message": message}}), http


@reviews_api.delete("/<int:site_id>/reviews/<int:review_id>")
@require_public_auth
def delete_site_review(site_id: int, review_id: int, current_user):
    """DELETE /api/sites/<site_id>/reviews/<review_id>
    Elimina (lógicamente) una reseña por su ID.

    Reglas:
      - Requiere sesión (user_id en cookie).
      - Solo el autor puede eliminar su reseña.
      - Si la reseña no existe o ya está eliminada, 404.
      - 204 sin contenido en éxito.
    """
    user_id = int(current_user.id)
    if not user_id:
        return _json_error("unauthorized", "Autenticación requerida", http=401)

    review = board.get_review_by_id(review_id)
    # board.get_review_by_id ya filtra eliminadas; si None -> no existe
    if not review or review.sitio_id != site_id:
        return _json_error("not_found", "Reseña no encontrada", http=404)

    if review.user_id != user_id:
        return _json_error(
            "forbidden",
            "No tienes permiso para eliminar esta reseña",
            http=403,
        )

    try:
        board.delete_review(review_id)
    except Exception:
        return _json_error(
            "server_error", "Ocurrió un error inesperado", http=500
        )

    # 204 No Content
    return ("", 204)
