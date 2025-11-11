from flask import Blueprint, jsonify

favorites = Blueprint("favorites_api", __name__, url_prefix="/api/favorites")


@favorites.get("")
def list_favorites():
    """
    Ejemplo mínimo: devuelve una lista estática de favoritos.
    Reemplazá la lógica por acceso a BD/board según necesites.
    """
    # ejemplo opcional: aceptar ?user_id= para filtrar (no usado en este stub)
    user_id = 1

    items = [
        {
            "id": 1,
            "nombre": "Teatro Colón",
            "ciudad": "Ciudad Autónoma de Buenos Aires",
            "visitas": 10,
        },
        {
            "id": 2,
            "nombre": "Fortín Histórico",
            "ciudad": "Córdoba",
            "visitas": 4,
        },
    ]

    return (
        jsonify(
            {"meta": {"count": len(items), "user_id": user_id}, "items": items}
        ),
        200,
    )
