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
    """Obtiene los detalles completos de un sitio turístico por su ID.

    Consulta el sitio en la base de datos, incrementa su contador de visitas
    y retorna toda la información del sitio en formato JSON.

    Args:
        site_id (int): ID único del sitio turístico a consultar.

    Returns:
        tuple: Tupla con (response JSON, status_code) donde:
            - Si existe: JSON con success=True y data
            con el sitio completo (200)
            - Si no existe: JSON con success=False y mensaje de error (404)
    """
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

    if hasattr(sitio, "visible") and not getattr(sitio, "visible"):
        return (
            jsonify(
                {
                    "success": False,
                    "error": "Sitio no disponible",
                    "detail": "El sitio no se encuentra disponible",
                }
            ),
            404,
        )

    # Incrementar visitas pasando el sitio ya obtenido
    incrementar_visitas(sitio)

    return (
        jsonify(
            {
                "success": True,
                "data": _sitio_to_dict(sitio),
            }
        ),
        200,
    )
