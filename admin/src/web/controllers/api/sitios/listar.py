from flask import Blueprint, request, jsonify
from src.core import board
from datetime import datetime
import os
import traceback

sites_api = Blueprint("sites_api", __name__, url_prefix="/api/sites")


def _sitio_to_dict(s):
    """Serializa un objeto Sitio retornado por board.* a dict JSON-friendly."""
    return {
        "id": getattr(s, "id", None),
        "nombre": getattr(s, "nombre", None),
        "descripcion_breve": getattr(s, "descripcion_breve", None),
        "descripcion_completa": getattr(s, "descripcion_completa", None),
        "ciudad": getattr(s, "ciudad", None),
        "provincia": getattr(s, "provincia", None),
        "latitud": getattr(s, "latitud", None)
        or getattr(s, "lat", None)
        or getattr(s, "latitude", None),
        "longitud": getattr(s, "longitud", None)
        or getattr(s, "long", None)
        or getattr(s, "longitude", None),
        "visible": getattr(s, "visible", None),
        "estado_conservacion": getattr(s, "estado_conservacion", None)
        or getattr(s, "state_of_conservation", None),
        "fecha_registro": (
            s.fecha_registro.isoformat()
            if getattr(s, "fecha_registro", None)
            else None
        ),
        "tags": [
            {
                "id": getattr(t, "id", None),
                "nombre": getattr(t, "nombre", None),
                "slug": getattr(t, "slug", None),
            }
            for t in (getattr(s, "tags", []) or [])
        ],
        "visitas": getattr(s, "visitas", None),
        "puntaje_promedio": float(getattr(s, "puntaje_promedio", 0) or 0),
    }


@sites_api.get("")
def list_sites():
    try:
        # Parámetros esperados por la especificación
        name = request.args.get("name", type=str)
        description = request.args.get("description", type=str)
        city = request.args.get("city", type=str)
        province = request.args.get("province", type=str)
        tags = request.args.get("tags", type=str)  # coma-separados
        # CORRECCIÓN: sólo pasar default; no pasar un tercer arg
        order_by = request.args.get("order_by", "latest")
        lat = request.args.get("lat", type=float)
        longi = request.args.get("long", request.args.get("lng"), type=float)
        radius = request.args.get("radius", type=float)
        page = max(1, request.args.get("page", 1, type=int))
        per_page = request.args.get("per_page", 20, type=int)
        per_page = max(1, min(25, per_page))
        offset = (page - 1) * per_page

        # Construir filtros compatible con board.get_sitios_filtrados
        filtros = {
            "texto": None,
            "ciudad": city or "",
            "provincia": province or "",
            "estado": "",
            "fecha_desde": "",
            "fecha_hasta": "",
            "visible": "",
            "orden_campo": "fecha_registro",
            "orden_direccion": "desc",
            "tags": [],
            "order_by": order_by,
        }

        # Combinar name + description en el filtro texto (sitio_controller usa 'texto')
        textos = []
        if name:
            textos.append(name.strip())
        if description:
            textos.append(description.strip())
        if textos:
            filtros["texto"] = " ".join(textos)

        if tags:
            # aceptar "a,b,c" o parámetro repetido en query (ya viene como string)
            filtros["tags"] = [t.strip() for t in tags.split(",") if t.strip()]

        # order_by -> mapeo simple (mantenemos mapeos previos)
        if order_by == "latest":
            filtros["orden_campo"] = "fecha_registro"
            filtros["orden_direccion"] = "desc"
        elif order_by == "oldest":
            filtros["orden_campo"] = "fecha_registro"
            filtros["orden_direccion"] = "asc"
        elif order_by == "name":
            filtros["orden_campo"] = "nombre"
            filtros["orden_direccion"] = "asc"
        elif order_by == "city":
            filtros["orden_campo"] = "ciudad"
            filtros["orden_direccion"] = "asc"
        # Si viene 'popular' lo dejamos en filtros['order_by'] para que board lo interprete.

        # LOG para depuración
        print(
            "[api/sites] filtros:",
            filtros,
            "limit:",
            per_page,
            "offset:",
            offset,
        )

        # obtener datos usando las funciones ya usadas por el controlador
        sitios = board.get_sitios_filtrados(
            filtros=filtros, limit=per_page, offset=offset
        )
        total = board.count_sitios_filtrados(filtros=filtros)

        items = [_sitio_to_dict(s) for s in sitios]

        return (
            jsonify(
                {
                    "meta": {
                        "page": page,
                        "per_page": per_page,
                        "total": total,
                        "generated_at": datetime.utcnow().isoformat() + "Z",
                    },
                    "items": items,
                }
            ),
            200,
        )

    except Exception as e:
        # Mostrar traza solo en desarrollo para poder depurar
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
        # en producción mantener mensaje genérico
        print("[api/sites] excepción:", str(e))
        traceback.print_exc()
        return jsonify({"error": "Error interno del servidor"}), 500
