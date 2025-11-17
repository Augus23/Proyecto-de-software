def validar_sitio(data):
    """
    Valida los campos de un sitio histórico.
    Devuelve una lista de errores (vacía si no hay errores)
    """
    errores = []
    obligatorios = [
        "nombre",
        "descripcion_breve",
        "ciudad",
        "provincia",
        "estado_conservacion",
        "categoria",
    ]
    for campo in obligatorios:
        if not data.get(campo):
            errores.append(f"El campo '{campo}' es obligatorio.")

    # Numéricos
    for num_field, cast, msg in [
        ("latitud", float, "Latitud inválida."),
        ("longitud", float, "Longitud inválida."),
        ("anio_inauguracion", int, "Año de inauguración inválido."),
    ]:
        valor = data.get(num_field)
        if valor not in (
            None,
            "",
        ):
            try:
                cast(valor)
            except Exception:
                errores.append(msg)

    return errores


def validar_query_sitios(args):
    """
    Retorna (errors, page, per_page).
    page >=1.
    per_page entre 1 y 100 (default 20).
    lat/long, si presentes, validados.
    """
    errors = {}

    # page
    page_raw = args.get("page", 1)
    try:
        page = int(page_raw)
    except Exception:
        page = 1
    if page < 1:
        page = 1

    # per_page
    per_page_present = "per_page" in args
    per_raw = args.get("per_page", 20)
    try:
        per_page = int(per_raw)
    except Exception:
        per_page = None
    if per_page_present:
        if per_page is None or not (1 <= per_page <= 100):
            errors.setdefault("per_page", []).append(
                "Must be between 1 and 100"
            )
    if per_page is None:
        per_page = 20
    per_page = max(1, min(100, per_page))

    # lat / long
    if "lat" in args:
        lat = args.get("lat", type=float)
        if lat is None or not (-90.0 <= float(lat) <= 90.0):
            errors.setdefault("lat", []).append("Must be a valid latitude")
    if "long" in args:
        lng = args.get("long", type=float)
        if lng is None or not (-180.0 <= float(lng) <= 180.0):
            errors.setdefault("long", []).append("Must be a valid longitude")

    return errors, page, per_page
