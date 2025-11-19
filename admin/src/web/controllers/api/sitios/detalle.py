from flask import Blueprint, jsonify
from src.core.board import get_sitio_by_id, incrementar_visitas
from src.web.controllers.api.sitios.listar import (
    _sitio_to_dict,
)

sites_detail_api = Blueprint(
    "sites_detail_api", __name__, url_prefix="/api/sites"
)


@sites_detail_api.get("/<int:site_id>")
def get_site_details(site_id):
    sitio = get_sitio_by_id(site_id)

    if sitio is None:
        return (
            jsonify(
                {
                    "success": False,
                    "error": "Sitio no encontrado",
                    "detail": f"No existe un sitio con id {site_id}",
                }
            ),
            404,
        )

    # Incrementar visitas usando la función de board
    incrementar_visitas(site_id)

    return (
        jsonify(
            {
                "success": True,
                "data": _sitio_to_dict(sitio),
            }
        ),
        200,
    )
