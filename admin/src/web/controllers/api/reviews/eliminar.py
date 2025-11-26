from flask import jsonify
from src.core import board
from src.web.controllers.api.reviews.listar import reviews_api
from src.web.controllers.api.auth.helpers import require_public_auth


def _json_error(code: str, message: str, http=400):
    """Genera una respuesta JSON de error estandarizada.

    Crea un diccionario de error con el formato esperado por la API
    y lo convierte en una respuesta JSON con el código HTTP apropiado.

    Args:
        code (str): Código de error identificador.
        message (str): Mensaje descriptivo del error.
        http (int): Código de estado HTTP (default: 400).

    Returns:
        tuple: Tupla con (Response JSON, código HTTP).
    """
    return jsonify({"error": {"code": code, "message": message}}), http


@reviews_api.delete("/<int:site_id>/reviews/<int:review_id>")
@require_public_auth
def delete_site_review(site_id: int, review_id: int, current_user):
    """Elimina (lógicamente) una reseña por su ID.

    Permite al autor de una reseña eliminarla. Solo el usuario que creó
    la reseña puede eliminarla. La eliminación es lógica (soft delete).

    Args:
        site_id (int): ID del sitio al que pertenece la reseña.
        review_id (int): ID de la reseña a eliminar.
        current_user: Usuario autenticado inyectado por el decorador.

    Returns:
        Response: 204 sin contenido si tiene éxito,
        401 si no está autenticado, 403 si no es el autor,
        404 si la reseña no existe o ya está eliminada,
        o 500 si ocurre un error del servidor.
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
