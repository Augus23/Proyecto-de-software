from flask import session, jsonify
from src.core import board
from src.web.controllers.api.reviews.listar import reviews_api


def _json_error(code: str, message: str, http=400):
    return jsonify({"error": {"code": code, "message": message}}), http


@reviews_api.delete("/<int:site_id>/reviews/<int:review_id>")
def delete_site_review(site_id: int, review_id: int):
    """DELETE /api/sites/<site_id>/reviews/<review_id>
    Elimina (lógicamente) una reseña por su ID.

    Reglas:
      - Requiere sesión (user_id en cookie).
      - Solo el autor puede eliminar su reseña.
      - Si la reseña no existe o ya está eliminada, 404.
      - 204 sin contenido en éxito.
    """
    user_id = session.get("public_user_id")
    if not user_id:
        return _json_error("unauthorized", "Authentication required", http=401)

    review = board.get_review_by_id(review_id)
    # board.get_review_by_id ya filtra eliminadas; si None -> no existe
    if not review or review.sitio_id != site_id:
        return _json_error("not_found", "Review not found", http=404)

    if review.user_id != user_id:
        return _json_error(
            "forbidden",
            "You do not have permission to delete this review",
            http=403,
        )

    try:
        board.delete_review(review_id)
    except Exception:
        return _json_error(
            "server_error", "An unexpected error occurred", http=500
        )

    # 204 No Content
    return ("", 204)
