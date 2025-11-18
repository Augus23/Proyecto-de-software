from flask import Blueprint, jsonify, request
from src.core.database import db
from src.core.board.favorito import Favorito
from src.web.controllers.api.auth.helpers import require_public_auth
from src.core import board

favorites = Blueprint("favorites_api", __name__, url_prefix="/api")


@favorites.get("/me/favorites")
@require_public_auth
def list_user_favorites(current_user):  # Cambiar a current_user
    """Lista todos los sitios favoritos del usuario
    autenticado con paginación."""
    try:
        page = request.args.get("page", 1, type=int)
        per_page = request.args.get("per_page", 20, type=int)

        # Validar parámetros
        if page < 1:
            page = 1
        if per_page < 1 or per_page > 100:
            per_page = 20

        # Query paginada usando current_user.id
        query = db.session.query(Favorito).filter_by(user_id=current_user.id)

        pagination = query.paginate(
            page=page, per_page=per_page, error_out=False
        )

        items = []
        for fav in pagination.items:
            sitio = fav.sitio
            if sitio:
                items.append(
                    {
                        "id": fav.id,
                        "sitio_id": sitio.id,
                        "nombre": sitio.nombre,
                        "ciudad": sitio.ciudad,
                        "provincia": sitio.provincia,
                        "imagen": (
                            sitio.imagenes[0].ruta if sitio.imagenes else None
                        ),
                        "inserted_at": (
                            fav.inserted_at.isoformat()
                            if fav.inserted_at
                            else None
                        ),
                    }
                )

        return (
            jsonify(
                {
                    "data": items,
                    "meta": {
                        "page": page,
                        "per_page": per_page,
                        "total": pagination.total,
                        "total_pages": pagination.pages,
                    },
                }
            ),
            200,
        )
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


@favorites.get("/sites/<int:site_id>/favorite")
@require_public_auth
def check_favorite(site_id, current_user):  # Cambiar orden y nombre
    """Verifica si el sitio está marcado como favorito por el usuario."""
    try:
        # Verificar que el sitio existe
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

        es_favorito = board.is_favorito(site_id, current_user.id)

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
def add_favorite(site_id, current_user):  # Cambiar orden y nombre
    """Marca un sitio como favorito."""
    try:
        # Verificar que el sitio existe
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

        # Si ya es favorito, no hacer nada
        if board.is_favorito(site_id, current_user.id):
            return "", 204

        # Agregar a favoritos
        board.toggle_favorito(site_id, current_user.id)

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
def remove_favorite(site_id, current_user):  # Cambiar orden y nombre
    """Elimina un sitio de favoritos."""
    try:
        # Verificar que el sitio existe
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

        # Verificar que está en favoritos
        if not board.is_favorito(site_id, current_user.id):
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

        # Eliminar de favoritos
        board.toggle_favorito(site_id, current_user.id)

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
