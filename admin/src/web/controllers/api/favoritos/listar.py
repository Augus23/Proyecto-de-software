from flask import Blueprint, jsonify, request
from src.core.board.favorito import Favorito  # noqa: F401
from src.core.board.sitios import Sitio  # noqa: F401
from src.web.controllers.api.auth.helpers import require_public_auth
from src.core import board
import math

favorites = Blueprint("favorites_api", __name__, url_prefix="/api")


def _iso_z(dt):
    """Normaliza datetime a ISO con sufijo Z.

    Convierte un objeto datetime a formato ISO 8601 y agrega
    el sufijo 'Z' si no está presente.

    Args:
        dt: Objeto datetime a convertir.

    Returns:
        str | None: String en formato ISO con sufijo Z o None si falla.
    """
    if not dt:
        return None
    try:
        s = dt.isoformat()
        if not s.endswith("Z"):
            s += "Z"
        return s
    except Exception:
        return None


@favorites.get("/me/favorites")
@require_public_auth
def list_user_favorites(current_user):
    """Lista todos los sitios favoritos del usuario autenticado con paginación.

    Obtiene la lista de sitios marcados como favoritos por el usuario actual,
    aplicando paginación y filtrando solo sitios visibles en el portal público.
    Incluye información completa de cada sitio
    (imágenes, tags, ubicación, etc).

    Args:
        current_user: Usuario autenticado inyectado por el decorador.

    Query Parameters:
        page (int): Número de página (default: 1).
        per_page (int): Elementos por página (default: 20, max: 100).

    Returns:
        Response: JSON con lista de favoritos paginada y metadatos,
        o error 500 si ocurre un problema.
    """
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

        # Obtener favoritos paginados (solo sitios visibles en portal público)
        sitios_favoritos = board.get_favoritos_by_user(
            user_id, per_page, offset, only_visible=True
        )

        # Contar total (coincidente con el filtro visible)
        total = board.count_favoritos_by_user(user_id, only_visible=True)

        items = []
        for sitio in sitios_favoritos:
            # Obtener imágenes (igual que en sitios/listar.py)
            raw_images = getattr(sitio, "imagenes", []) or []
            images = []
            for im in raw_images:
                images.append(
                    {
                        "id": getattr(im, "id", None),
                        "url": getattr(im, "url", None),
                        "title": getattr(im, "title", None),
                        "description": getattr(im, "description", None),
                        "order": getattr(im, "order", None),
                        "portrait": bool(getattr(im, "portrait", False)),
                    }
                )

            # Tags
            tags = []
            raw_tags = getattr(sitio, "tags", None) or []
            for t in raw_tags:
                if isinstance(t, str):
                    tags.append(t)
                else:
                    nombre = (
                        getattr(t, "nombre", None)
                        or getattr(t, "name", None)
                        or ""
                    )
                    if nombre:
                        tags.append(nombre)

            items.append(
                {
                    "id": sitio.id,
                    "name": sitio.nombre,
                    "short_description": sitio.descripcion_breve or "",
                    "description": sitio.descripcion_completa or "",
                    "city": sitio.ciudad,
                    "province": sitio.provincia,
                    "country": "AR",
                    "lat": float(sitio.latitud) if sitio.latitud else None,
                    "long": float(sitio.longitud) if sitio.longitud else None,
                    "tags": tags,
                    "state_of_conservation": sitio.estado_conservacion or "",
                    "inserted_at": _iso_z(sitio.fecha_registro),
                    "updated_at": None,  # No hay campo updated en Sitio
                    "puntaje_promedio": getattr(
                        sitio, "puntaje_promedio", None
                    ),
                    "visitas": getattr(sitio, "visitas", None),
                    "images": images,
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
