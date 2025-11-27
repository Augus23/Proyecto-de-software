from flask import Blueprint, jsonify, request
from src.core.board.favorito import Favorito  # noqa: F401
from src.core.board.sitios import Sitio  # noqa: F401
from src.web.controllers.api.auth.helpers import require_public_auth
from src.core import board
import math
from src.web.controllers.api.sitios.listar import _sitio_to_dict

favorites = Blueprint("favorites_api", __name__, url_prefix="/api")


@favorites.get("/me/favorites")
@require_public_auth
def list_user_favorites(current_user):
    """Lista sitios favoritos del usuario autenticado (paginado)."""
    try:
        page = request.args.get("page", 1, type=int)
        per_page = request.args.get("per_page", 20, type=int)
        if page < 1:
            page = 1
        if per_page < 1 or per_page > 100:
            per_page = 20

        user_id = current_user.id
        offset = (page - 1) * per_page

        sitios_favoritos = board.get_favoritos_by_user(
            user_id, per_page, offset, only_visible=True
        )
        total = board.count_favoritos_by_user(user_id)
        total_pages = math.ceil(total / per_page) if total else 0

        items = [_sitio_to_dict(s) for s in sitios_favoritos]

        return (
            jsonify(
                {
                    "data": items,
                    "meta": {
                        "page": page,
                        "per_page": per_page,
                        "total": total,
                        "total_pages": total_pages,
                    },
                }
            ),
            200,
        )
    except Exception:
        return (
            jsonify(
                {
                    "error": {
                        "code": "server_error",
                        "message": "An unexpected error occurred",
                    }
                }
            ),
            500,
        )


@favorites.get("/sites/<int:site_id>/favorite")
@require_public_auth
def check_favorite(site_id, current_user):
    """Verifica si el sitio está marcado como favorito por el usuario.

    Consulta si un sitio específico está en la lista de favoritos
    del usuario autenticado.

    Args:
        site_id (int): ID del sitio a verificar.
        current_user: Usuario autenticado inyectado por el decorador.

    Returns:
        Response: JSON con {"is_favorite": bool} y código 200,
        404 si el sitio no existe, o 500 si ocurre un error.
    """
    try:
        user_id = current_user.id

        sitio = board.get_sitio_by_id(site_id)
        if not sitio:
            return (
                jsonify(
                    {
                        "error": {
                            "code": "not_found",
                            "message": "Site not found",
                        }
                    }
                ),
                404,
            )

        es_favorito = board.is_favorito(site_id, user_id)

        if es_favorito:
            return jsonify({"is_favorite": True}), 200
        return jsonify({"is_favorite": False}), 200

    except Exception as e:
        return (
            jsonify(
                {
                    "error": {
                        "code": "server_error",
                        "message": "An unexpected error occurred",
                    }
                }
            ),
            500,
        )


@favorites.put("/sites/<int:site_id>/favorite")
@require_public_auth
def add_favorite(site_id, current_user):
    """Marca un sitio como favorito.

    Agrega un sitio a la lista de favoritos del usuario autenticado.
    Si ya está marcado como favorito, retorna 204 sin modificar.

    Args:
        site_id (int): ID del sitio a marcar como favorito.
        current_user: Usuario autenticado inyectado por el decorador.

    Returns:
        Response: 204 sin contenido si tiene éxito,
        404 si el sitio no existe, o 500 si ocurre un error.
    """
    try:
        user_id = current_user.id

        sitio = board.get_sitio_by_id(site_id)
        if not sitio:
            return (
                jsonify(
                    {
                        "error": {
                            "code": "not_found",
                            "message": "Site not found",
                        }
                    }
                ),
                404,
            )

        if board.is_favorito(site_id, user_id):
            return "", 204

        board.toggle_favorito(site_id, user_id)
        return "", 204

    except Exception as e:
        return (
            jsonify(
                {
                    "error": {
                        "code": "server_error",
                        "message": "An unexpected error occurred",
                    }
                }
            ),
            500,
        )


@favorites.delete("/sites/<int:site_id>/favorite")
@require_public_auth
def remove_favorite(site_id, current_user):
    """Elimina un sitio de favoritos.

    Remueve un sitio de la lista de favoritos del usuario autenticado.
    Si el sitio no está en favoritos, retorna 404.

    Args:
        site_id (int): ID del sitio a eliminar de favoritos.
        current_user: Usuario autenticado inyectado por el decorador.

    Returns:
        Response: 204 sin contenido si tiene éxito,
        404 si el sitio no existe o no está en favoritos,
        o 500 si ocurre un error.
    """
    try:
        user_id = current_user.id

        sitio = board.get_sitio_by_id(site_id)
        if not sitio:
            return (
                jsonify(
                    {
                        "error": {
                            "code": "not_found",
                            "message": "Site not found",
                        }
                    }
                ),
                404,
            )

        if not board.is_favorito(site_id, user_id):
            return (
                jsonify(
                    {
                        "error": {
                            "code": "not_found",
                            "message": "Site not found",
                        }
                    }
                ),
                404,
            )

        board.toggle_favorito(site_id, user_id)
        return "", 204

    except Exception as e:
        return (
            jsonify(
                {
                    "error": {
                        "code": "server_error",
                        "message": "An unexpected error occurred",
                    }
                }
            ),
            500,
        )
