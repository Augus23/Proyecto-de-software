from src.web.controllers.api.auth.helpers import optional_public_auth
from flask import Blueprint, request, jsonify
from src.core import board
from src.core.board.review import ReviewStatus
from src.web.controllers.validaciones.validacion_sitio import (
    validar_query_sitios,
)
import re
import traceback

sites_api = Blueprint("sites_api", __name__, url_prefix="/api/sites")


def _iso_z(dt):
    """Convierte un objeto datetime a formato ISO 8601 con sufijo Z.

    Args:
        dt: Objeto datetime a convertir.

    Returns:
        str | None: String en formato ISO con 'Z' al final, o None
        si dt es None/inválido.
    """
    if not dt:
        return None
    try:
        # Normalizar a string con sufijo Z
        s = dt.isoformat()
        if not s.endswith("Z"):
            s += "Z"
        return s
    except Exception:
        return None


_slug_re = re.compile(r"[^a-z0-9]+", re.IGNORECASE)


def _slugify(value: str) -> str:
    """Convierte un string a formato slug (minúsculas, guiones, sin espacios).

    Args:
        value (str): String a convertir en slug.

    Returns:
        str: String en formato slug o string vacío si value es None/vacío.
    """
    if not value:
        return ""
    v = str(value).strip().lower()
    v = _slug_re.sub("-", v).strip("-")
    return v


def _sitio_to_dict(sitio):
    """Convierte un objeto Sitio al esquema público de la API.

    Transforma un modelo de base de datos Sitio en un diccionario JSON
    compatible con la API pública, incluyendo tags, imágenes y reseñas.

    Args:
        sitio: Objeto Sitio del modelo de base de datos.

    Returns:
        dict: Diccionario con toda la información del sitio en formato API.
    """
    # Tags
    raw_tags = (
        (getattr(sitio, "tags", None) or []) if hasattr(sitio, "tags") else []
    )
    tags = []
    for t in raw_tags:
        if isinstance(t, str):
            tags.append(_slugify(t))
        else:
            slug = getattr(t, "slug", None) or _slugify(
                getattr(t, "nombre", None) or getattr(t, "name", None) or ""
            )
            if slug:
                tags.append(slug)

    # Timestamps
    inserted = getattr(sitio, "fecha_registro", None) or getattr(
        sitio, "inserted_at", None
    )
    updated = getattr(sitio, "fecha_actualizacion", None) or getattr(
        sitio, "updated_at", None
    )

    # NUEVO: imágenes del sitio (url/title/description/order/portrait)
    raw_images = getattr(sitio, "imagenes", []) or []
    images = []
    for im in raw_images:
        images.append(
            {
                "id": getattr(im, "id", None),
                "url": getattr(
                    im, "url", None
                ),  # clave/objeto en MinIO (p.ej. sitios/{id}/file.jpg)
                "title": getattr(im, "title", None),
                "description": getattr(im, "description", None),
                "order": getattr(im, "order", None),
                "portrait": bool(getattr(im, "portrait", False)),
            }
        )

    # Contar SOLO reseñas aprobadas y no eliminadas
    all_reviews = getattr(sitio, "reviews", []) or []
    approved_reviews = [
        r
        for r in all_reviews
        if r.estado == ReviewStatus.Aprobada
        and not r.eliminada  # <-- Comparar con el enum
    ]
    reviews_count = len(approved_reviews)

    return {
        "id": getattr(sitio, "id", None),
        "name": getattr(sitio, "nombre", None) or getattr(sitio, "name", None),
        "short_description": getattr(sitio, "descripcion_breve", None)
        or getattr(sitio, "short_description", None),
        "description": getattr(sitio, "descripcion_completa", None)
        or getattr(sitio, "description", None),
        "city": getattr(sitio, "ciudad", None) or getattr(sitio, "city", None),
        "province": getattr(sitio, "provincia", None)
        or getattr(sitio, "province", None),
        "country": getattr(sitio, "pais", None)
        or getattr(sitio, "country", None)
        or "AR",
        "lat": getattr(sitio, "latitud", None)
        or getattr(sitio, "lat", None)
        or getattr(sitio, "latitude", None),
        "long": getattr(sitio, "longitud", None)
        or getattr(sitio, "long", None)
        or getattr(sitio, "longitude", None),
        "tags": tags,
        "state_of_conservation": getattr(sitio, "estado_conservacion", None)
        or getattr(sitio, "state_of_conservation", None),
        "inserted_at": _iso_z(inserted),
        "updated_at": _iso_z(updated),
        "puntaje_promedio": getattr(sitio, "puntaje_promedio", None),
        "visitas": getattr(sitio, "visitas", None),
        "images": images,
        "reviews_count": reviews_count,
    }


def _parse_order_by(value):
    """Valida y normaliza el parámetro de ordenamiento.

    Args:
        value (str): Valor del parámetro order_by recibido.

    Returns:
        str: Valor válido de ordenamiento o 'latest' por defecto.
    """
    v = (value or "latest").lower().strip()
    valid = {
        "latest",
        "oldest",
        "popular",
        "popular_desc",
        "rating-5-1",
        "rating-1-5",
        "nombre_asc",
        "nombre_desc",
    }
    return v if v in valid else "latest"


def _build_filters(args, user_id=None):
    """Construye el diccionario de filtros para board.get_sitios_filtrados.

    Extrae y procesa los parámetros de query para construir un diccionario
    de filtros compatible con la función de búsqueda del core.

    Args:
        args: Objeto request.args con los parámetros de query.

    Returns:
        dict: Diccionario con filtros procesados y validados.
    """
    name = args.get("name", type=str)
    description = args.get("description", type=str)
    city = args.get("city", type=str)
    province = args.get("province", type=str)
    tags = args.get("tags", type=str)
    order_by = _parse_order_by(args.get("order_by", "latest"))
    lat = args.get("lat", type=float)
    long = args.get("long", type=float)
    radius = args.get("radius", type=float)
    favorites = args.get("favorites", type=str)

    # Usar geofiltro solo si los tres están presentes
    if not (lat is not None and long is not None and radius is not None):
        lat = long = radius = None
    else:
        # Limitar radio entre 50 m y 50 km
        try:
            radius = float(radius)
        except Exception:
            radius = None
        if radius is not None:
            radius = max(50.0, min(50_000.0, radius))

    texto = (
        " ".join(
            filter(
                None,
                [name and name.strip(), description and description.strip()],
            )
        )
        or None
    )

    filtros = {
        "texto": texto,
        "ciudad": city or "",
        "provincia": province or "",
        "estado": "",
        "fecha_desde": "",
        "fecha_hasta": "",
        "visible": "",
        "orden_campo": "fecha_registro",
        "orden_direccion": "desc",
        "tags": (
            [t.strip() for t in tags.split(",") if t.strip()] if tags else []
        ),
        "order_by": order_by,
        "lat": lat,
        "long": long,
        "radius": radius,
    }

    # Solo aplicar filtro de favoritos si hay usuario autenticado
    if favorites and favorites.strip().lower() in (
        "1",
        "true",
        "t",
        "yes",
        "on",
    ):
        if user_id:
            filtros["favoritos_user_id"] = int(user_id)

    return filtros


@sites_api.get("")
@optional_public_auth
def list_sites(current_user):
    """Lista sitios turísticos con filtros y paginación.

    Endpoint principal para obtener lista paginada de sitios con soporte para
    filtrado por texto, ubicación, tags, ordenamiento y búsqueda geográfica.

    Query Parameters:
        page (int): Número de página (default: 1)
        per_page (int): Items por página (default: 12)
        name (str): Filtro por nombre
        description (str): Filtro por descripción
        city (str): Filtro por ciudad
        province (str): Filtro por provincia
        tags (str): Filtro por tags (separados por coma)
        order_by (str): Ordenamiento (latest, oldest, popular, rating, etc.)
        lat (float): Latitud para búsqueda geográfica
        long (float): Longitud para búsqueda geográfica
        radius (float): Radio en metros (50-50000)

    Returns:
        tuple: Tupla con (response JSON, status_code) donde:
            - 200: JSON con data (lista de sitios) y meta (paginación)
            - 400: JSON con errores de validación
            - 500: JSON con error del servidor
    """
    try:
        errors, page, per_page = validar_query_sitios(request.args)
        if errors:
            return (
                jsonify(
                    {
                        "error": {
                            "code": "invalid_query",
                            "message": "Parameter validation failed",
                            "details": errors,
                        }
                    }
                ),
                400,
            )

        offset = (page - 1) * per_page

        # Pasar el user_id (puede ser None si no está autenticado)
        filtros = _build_filters(
            request.args, user_id=current_user.id if current_user else None
        )
        # Forzar sólo visibles
        filtros["visible"] = "1"

        # Datos
        sitios = board.get_sitios_filtrados(
            filtros=filtros, limit=per_page, offset=offset
        )
        total = board.count_sitios_filtrados(filtros=filtros)

        # Respuesta
        response = {
            "data": [_sitio_to_dict(s) for s in sitios],
            "meta": {
                "page": page,
                "per_page": per_page,
                "total": total,
            },
        }
        return jsonify(response), 200

    except Exception as e:
        print("[api/sites] excepción:", e)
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
