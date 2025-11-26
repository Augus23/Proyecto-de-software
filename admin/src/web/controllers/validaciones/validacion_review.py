from __future__ import annotations
from datetime import datetime, time
from typing import Mapping, Tuple, Dict, Any
from src.core import board


def construir_filtros_reviews(
    args: Mapping[str, Any]
) -> Tuple[Dict[str, Any], Dict[str, Any]]:
    """Construye los filtros de reviews separando valores para UI y
    para query.

    - Mantiene strings en "filtros" para preservar parámetros en
    la UI/paginación.
    - Convierte fechas (YYYY-MM-DD) a rangos datetime en
    "filtros_query" para
    el dominio.

    Args:
        args (Mapping[str, Any]): Diccionario tipo request.args con
        parámetros
        de filtro.

    Returns:
        tuple[dict, dict]: (filtros_ui, filtros_query)
    """
    # Leer fechas crudas para UI/paginación
    raw_inicio = (args.get("fecha_inicio", "") or "").strip()
    raw_fin = (args.get("fecha_fin", "") or "").strip()

    filtros = {
        "estado": (args.get("estado", "") or "").strip(),
        "sitio_nombre": (args.get("sitio_nombre", "") or "").strip(),
        "usuario": (args.get("usuario", "") or "").strip(),
        "calificacion": (args.get("calificacion", "") or "").strip(),
        "puntuacion_min": (args.get("puntuacion_min", "") or "").strip(),
        "puntuacion_max": (args.get("puntuacion_max", "") or "").strip(),
        # Mantener strings en filtros para que la UI y paginación
        # preserven parámetros
        "fecha_inicio": raw_inicio,
        "fecha_fin": raw_fin,
        "orden_campo": args.get("orden_campo", "inserted_at"),
        "orden_direccion": args.get("orden_direccion", "desc"),
    }

    def _parse_date_yyyy_mm_dd(s: str):
        try:
            return datetime.strptime(s, "%Y-%m-%d").date()
        except Exception:
            return None

    fi_date = _parse_date_yyyy_mm_dd(raw_inicio)
    ff_date = _parse_date_yyyy_mm_dd(raw_fin)

    filtros_query = dict(filtros)
    filtros_query["fecha_inicio"] = (
        datetime.combine(fi_date, time.min) if fi_date else None
    )
    filtros_query["fecha_fin"] = (
        datetime.combine(ff_date, time.max) if ff_date else None
    )

    return filtros, filtros_query


message_motivo_obligatorio = "Motivo de rechazo obligatorio"
message_motivo_largo = "Motivo demasiado largo (máx. 200 caracteres)"


def validar_motivo_rechazo(motivo: str) -> None:
    """Valida el motivo de rechazo recibido desde el frontend.

    Reglas:
      - Debe estar presente (no vacío tras strip)
      - Longitud máxima 200 caracteres

    Args:
        motivo (str): Motivo recibido del formulario.

    Raises:
        ValueError: Si el motivo es inválido.
    """
    if motivo is None:
        raise ValueError(message_motivo_obligatorio)
    motivo = motivo.strip()
    if not motivo:
        raise ValueError(message_motivo_obligatorio)
    if len(motivo) > 200:
        raise ValueError(message_motivo_largo)


def validar_existencia_review(review_id: int):
    """Obtiene la reseña o lanza un error si no existe.

    Centraliza la validación de existencia para que el controller no tenga
    lógica de validación inline.

    Args:
        review_id (int): ID de la reseña.

    Returns:
        Review: La instancia encontrada.

    Raises:
        ValueError: Si no existe la reseña.
    """
    review = board.get_review_by_id(review_id)
    if not review:
        raise ValueError("Reseña no encontrada")
    return review
