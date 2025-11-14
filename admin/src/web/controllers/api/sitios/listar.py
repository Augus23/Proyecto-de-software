from flask import Blueprint, request, jsonify
from src.core import board
from datetime import datetime
import os
import traceback

sites_api = Blueprint("sites_api", __name__, url_prefix="/api/sites")


def _sitio_to_dict(sitio):
    """Convierte un objeto Sitio a un diccionario JSON-friendly."""
    return {
        "id": getattr(sitio, "id", None),
        "nombre": getattr(sitio, "nombre", None),
        "descripcion_breve": getattr(sitio, "descripcion_breve", None),
        "descripcion_completa": getattr(sitio, "descripcion_completa", None),
        "ciudad": getattr(sitio, "ciudad", None),
        "provincia": getattr(sitio, "provincia", None),
        "latitud": getattr(sitio, "latitud", None)
        or getattr(sitio, "lat", None)
        or getattr(sitio, "latitude", None),
        "longitud": getattr(sitio, "longitud", None)
        or getattr(sitio, "long", None)
        or getattr(sitio, "longitude", None),
        "visible": getattr(sitio, "visible", None),
        "estado_conservacion": getattr(sitio, "estado_conservacion", None)
        or getattr(sitio, "state_of_conservation", None),
        "fecha_registro": (
            sitio.fecha_registro.isoformat()
            if getattr(sitio, "fecha_registro", None)
            else None
        ),
        "tags": [
            {
                "id": getattr(tag, "id", None),
                "nombre": getattr(tag, "nombre", None),
                "slug": getattr(tag, "slug", None),
            }
            for tag in getattr(sitio, "tags", []) or []
        ],
        "visitas": getattr(sitio, "visitas", None),
        "puntaje_promedio": float(getattr(sitio, "puntaje_promedio", 0) or 0),
    }


def _parse_order_by(value):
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
    if v in valid:
        return v
    # alias opcionales
    if v == "name_asc":
        return "nombre_asc"
    if v == "name_desc":
        return "nombre_desc"
    if v == "popular_asc":
        return "popular"  # menos visitados
    return "latest"


def _build_filters(args):
    """Construye el diccionario de filtros esperado por
    board.get_sitios_filtrados."""
    name = args.get("name", type=str)
    description = args.get("description", type=str)
    city = args.get("city", type=str)
    province = args.get("province", type=str)
    tags = args.get("tags", type=str)
    order_by = _parse_order_by(args.get("order_by", "latest"))
    lat = args.get("lat", type=float)
    long = args.get("long", type=float)
    radius = args.get("radius", type=float)

    # Validación básica de rangos
    if lat is not None and not (-90.0 <= lat <= 90.0):
        lat = None
    if long is not None and not (-180.0 <= long <= 180.0):
        long = None
    if radius is not None:
        try:
            radius = float(radius)
        except Exception:
            radius = None
    if radius is not None:
        # limitar entre 50 m y 50 km
        radius = max(50.0, min(50_000.0, radius))

    # Solo usar si los tres están presentes
    if not (lat is not None and long is not None and radius is not None):
        lat = long = radius = None

    # Texto combinado (name + description)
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
    }
    # pasar geo solo si están completos
    if lat is not None and long is not None and radius is not None:
        filtros["lat"] = lat
        filtros["long"] = long
        filtros["radius"] = radius
    else:
        filtros["lat"] = None
        filtros["long"] = None
        filtros["radius"] = None

    return filtros


@sites_api.get("")
def list_sites():
    try:
        # Paginación
        page = max(1, request.args.get("page", 1, type=int))
        per_page = max(1, min(25, request.args.get("per_page", 20, type=int)))
        offset = (page - 1) * per_page

        # Construir filtros (incluye lat/long/radius)
        filtros = _build_filters(request.args)

        print(
            f"[api/sites] filtros={filtros}, limit={per_page}, "
            f"offset={offset}"
        )

        # Obtener datos
        sitios = board.get_sitios_filtrados(
            filtros=filtros, limit=per_page, offset=offset
        )
        total = board.count_sitios_filtrados(filtros=filtros)

        response = {
            "meta": {
                "page": page,
                "per_page": per_page,
                "total": total,
                "generated_at": datetime.utcnow().isoformat() + "Z",
            },
            "items": [_sitio_to_dict(s) for s in sitios],
        }

        return jsonify(response), 200

    except Exception as e:
        print("[api/sites] excepción:", e)
        traceback.print_exc()

        # Mostrar traza solo en desarrollo
        if os.environ.get("FLASK_ENV") == "development":
            return (
                jsonify(
                    {
                        "error": "Error interno del servidor",
                        "exception": str(e),
                        "trace": traceback.format_exc(),
                    }
                ),
                500,
            )

        return jsonify({"error": "Error interno del servidor"}), 500
