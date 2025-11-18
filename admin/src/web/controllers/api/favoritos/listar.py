from flask import Blueprint, jsonify, request
from src.core.board.favorito import Favorito  # noqa: F401
from src.core.board.sitios import Sitio  # noqa: F401
from src.web.controllers.api.auth.helpers import require_public_auth
from src.core import board
import math

favorites = Blueprint("favorites_api", __name__, url_prefix="/api")


@favorites.get("/me/favorites")
@require_public_auth
def list_user_favorites(current_user):
    """Lista todos los sitios favoritos
    del usuario autenticado con paginación."""
    try:
        page = request.args.get("page", 1, type=int)
        per_page = request.args.get("per_page", 20, type=int)

        # Validar parámetros
        if page < 1:
            page = 1
        if per_page < 1 or per_page > 100:
            per_page = 20

        user_id = current_user.id

        # Calcular offset
        offset = (page - 1) * per_page

        # Obtener favoritos paginados
        sitios_favoritos = board.get_favoritos_by_user(
            user_id, per_page, offset
        )

        # Contar total con función específica
        total = board.count_favoritos_by_user(user_id)

        items = []
        for sitio in sitios_favoritos:
            items.append(
                {
                    "id": sitio.id,
                    "sitio_id": sitio.id,
                    "nombre": sitio.nombre,
                    "ciudad": sitio.ciudad,
                    "provincia": sitio.provincia,
                    "imagen": (
                        sitio.imagenes[0].ruta if sitio.imagenes else None
                    ),
                    "inserted_at": None,
                }
            )

        # Calcular total de páginas
        total_pages = math.ceil(total / per_page) if total > 0 else 0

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

    except Exception as e:
        print(f"ERROR en list_user_favorites: {e}")
        import traceback

        traceback.print_exc()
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
    """Verifica si el sitio está marcado como favorito por el usuario."""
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
        print(f"ERROR en check_favorite: {e}")
        import traceback

        traceback.print_exc()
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
    """Marca un sitio como favorito."""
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
        print(f"ERROR en add_favorite: {e}")
        import traceback

        traceback.print_exc()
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
    """Elimina un sitio de favoritos."""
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
        print(f"ERROR en remove_favorite: {e}")
        import traceback

        traceback.print_exc()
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
