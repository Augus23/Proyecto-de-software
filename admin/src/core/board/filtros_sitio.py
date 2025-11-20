from __future__ import annotations
from typing import Dict, Iterable, Optional
from datetime import datetime
import math
from sqlalchemy import asc, desc, or_, func
from src.core.database import db
from src.core.board.sitios import Sitio

# FIX: importar Tag correctamente
from src.core.board.tag import Tag
from src.core.board.sitio_tag import SitioTag
from src.core.board.favorito import Favorito


def _parse_date(s: str) -> Optional[datetime]:
    if not s:
        return None
    for fmt in ("%Y-%m-%d", "%Y-%m-%d %H:%M:%S"):
        try:
            return datetime.strptime(s, fmt)
        except Exception:
            continue
    return None


def _ilike(col, text: str):
    return col.ilike(f"%{text}%")


def _apply_text_filter(query, texto: Optional[str]):
    if not texto:
        return query
    like = f"%{texto}%"
    cols = [Sitio.nombre]
    if hasattr(Sitio, "descripcion_breve"):
        cols.append(Sitio.descripcion_breve)
    if hasattr(Sitio, "descripcion_completa"):
        cols.append(Sitio.descripcion_completa)
    return query.filter(or_(*[c.ilike(like) for c in cols]))


def _apply_tags_filter(query, tags: Iterable[str]):
    """
    ANY: incluir sitios que tengan al menos uno de los tags.
    Acepta IDs y/o slugs/nombres.
    """
    raw = [t.strip() for t in (tags or []) if t and t.strip()]
    if not raw or Tag is None:
        return query

    ids, names = [], []
    for t in raw:
        try:
            ids.append(int(t))
        except ValueError:
            names.append(t)

    if names:
        rows = (
            db.session.query(Tag.id)
            .filter(
                or_(
                    Tag.slug.in_(names) if hasattr(Tag, "slug") else False,
                    Tag.nombre.in_(names) if hasattr(Tag, "nombre") else False,
                )
            )
            .all()
        )
        ids.extend(r[0] for r in rows)

    ids = list({i for i in ids if isinstance(i, int)})
    if not ids:
        return query.filter(Sitio.id == -1)

    # SUBQUERY: sitios que tengan ≥1 de esos tags (evita usar Sitio.tags)
    sub = (
        db.session.query(SitioTag.sitio_id)
        .filter(SitioTag.tag_id.in_(ids))
        .distinct()
        .subquery()
    )
    return query.filter(Sitio.id.in_(sub))


def _apply_simple_filters(query, filtros: Dict):
    if filtros.get("ciudad") and hasattr(Sitio, "ciudad"):
        query = query.filter(_ilike(Sitio.ciudad, filtros["ciudad"]))
    if filtros.get("provincia") and hasattr(Sitio, "provincia"):
        query = query.filter(_ilike(Sitio.provincia, filtros["provincia"]))
    if filtros.get("estado") and hasattr(Sitio, "estado_conservacion"):
        query = query.filter(
            _ilike(Sitio.estado_conservacion, filtros["estado"])
        )

    # Por defecto mostrar sólo sitios visibles = True, a menos que la
    # query incluya explícitamente un filtro `visible`.
    vis = filtros.get("visible")
    if hasattr(Sitio, "visible"):
        if vis is None or (isinstance(vis, str) and str(vis).strip() == ""):
            # comportamiento por defecto: sólo visibles
            query = query.filter(Sitio.visible.is_(True))
        else:
            vis_norm = str(vis).strip().lower()
            if vis_norm in ("1", "true", "t", "on", "yes", "si", "sí"):
                query = query.filter(Sitio.visible.is_(True))
            elif vis_norm in ("0", "false", "f", "off", "no"):
                query = query.filter(Sitio.visible.is_(False))

    fd = _parse_date(str(filtros.get("fecha_desde", "")))
    fh = _parse_date(str(filtros.get("fecha_hasta", "")))
    if fd and hasattr(Sitio, "fecha_registro"):
        query = query.filter(Sitio.fecha_registro >= fd)
    if fh and hasattr(Sitio, "fecha_registro"):
        query = query.filter(Sitio.fecha_registro <= fh)
    return query


def _apply_geo_filter(query, filtros: Dict):
    lat = filtros.get("lat")
    lng = filtros.get("long")
    radius = filtros.get("radius")
    if (
        isinstance(lat, (int, float))
        and isinstance(lng, (int, float))
        and isinstance(radius, (int, float))
        and radius > 0
    ):
        query = query.filter(
            Sitio.latitud.isnot(None),
            Sitio.longitud.isnot(None),
        )
        deg_lat = float(radius) / 111_320.0
        cos_lat = math.cos(math.radians(float(lat))) or 0.000001
        deg_lng = float(radius) / (111_320.0 * abs(cos_lat))
        min_lat = float(lat) - deg_lat
        max_lat = float(lat) + deg_lat
        min_lng = float(lng) - deg_lng
        max_lng = float(lng) + deg_lng
        query = query.filter(
            Sitio.latitud.between(min_lat, max_lat),
            Sitio.longitud.between(min_lng, max_lng),
        )
    return query


def _apply_favorites_filter(query, filtros: Dict):
    """Filtra por favoritos de un usuario si se provee favoritos_user_id."""
    user_id = filtros.get("favoritos_user_id")
    print(f"user_id: {user_id}")
    try:
        uid = int(user_id) if user_id is not None else None
    except Exception:
        uid = None
    if uid is None:
        return query
    # Join con Favorito para traer sólo sitios favoritos
    return query.join(Favorito, Favorito.sitio_id == Sitio.id).filter(
        Favorito.user_id == uid
    )


def _apply_ordering(query, filtros: Dict):
    ob = (filtros.get("order_by") or "").lower().strip()
    oc = (filtros.get("orden_campo") or "").lower().strip()
    od = (filtros.get("orden_direccion") or "desc").lower().strip()

    # Portal público (order_by)
    if ob:
        if ob == "nombre_asc":
            return query.order_by(asc(Sitio.nombre), Sitio.id.asc())
        if ob == "nombre_desc":
            return query.order_by(desc(Sitio.nombre), Sitio.id.asc())
        if ob == "latest":
            return query.order_by(desc(Sitio.fecha_registro), Sitio.id.desc())
        if ob == "oldest":
            return query.order_by(asc(Sitio.fecha_registro), Sitio.id.asc())
        if ob == "rating-5-1":
            return query.order_by(
                func.coalesce(Sitio.puntaje_promedio, 0).desc(),
                Sitio.fecha_registro.desc(),
                Sitio.id.desc(),
            )
        if ob == "rating-1-5":
            return query.order_by(
                func.coalesce(Sitio.puntaje_promedio, 0).asc(),
                Sitio.fecha_registro.desc(),
                Sitio.id.desc(),
            )
        if ob == "popular_desc":
            return query.order_by(
                func.coalesce(Sitio.visitas, 0).desc(),
                Sitio.fecha_registro.desc(),
                Sitio.id.desc(),
            )
        if ob == "popular":
            return query.order_by(
                func.coalesce(Sitio.visitas, 0).asc(),
                Sitio.fecha_registro.desc(),
                Sitio.id.desc(),
            )

    # Panel admin (orden_campo + orden_direccion)
    if oc == "nombre":
        return query.order_by(
            asc(Sitio.nombre) if od == "asc" else desc(Sitio.nombre),
            Sitio.id.asc(),
        )
    if oc == "ciudad" and hasattr(Sitio, "ciudad"):
        return query.order_by(
            asc(Sitio.ciudad) if od == "asc" else desc(Sitio.ciudad),
            Sitio.id.asc(),
        )
    if oc == "provincia" and hasattr(Sitio, "provincia"):
        return query.order_by(
            asc(Sitio.provincia) if od == "asc" else desc(Sitio.provincia),
            Sitio.id.asc(),
        )
    if oc == "fecha_registro" and hasattr(Sitio, "fecha_registro"):
        return query.order_by(
            (
                asc(Sitio.fecha_registro)
                if od == "asc"
                else desc(Sitio.fecha_registro)
            ),
            Sitio.id.asc(),
        )

    # Default
    return query.order_by(desc(Sitio.fecha_registro), Sitio.id.desc())


def build_sitios_query(filtros: Dict):
    """
    Construye la query de sitios con filtros:
    - texto, ciudad, provincia, estado, visible, fecha_desde, fecha_hasta
    - tags (ids/slug/nombre)
    - lat, long, radius (m)
    - order_by o (orden_campo + orden_direccion)
    """
    query = db.session.query(Sitio).filter(Sitio.eliminado.is_(False))
    # Filtro global opcional: sólo sitios visibles en el portal público
    if filtros.get("solo_visibles"):
        if hasattr(Sitio, "visible"):
            query = query.filter(Sitio.visible.is_(True))
    query = _apply_text_filter(query, filtros.get("texto"))
    query = _apply_simple_filters(query, filtros)
    query = _apply_tags_filter(query, filtros.get("tags") or [])
    query = _apply_geo_filter(query, filtros)
    query = _apply_favorites_filter(query, filtros)
    query = _apply_ordering(query, filtros)
    return query
