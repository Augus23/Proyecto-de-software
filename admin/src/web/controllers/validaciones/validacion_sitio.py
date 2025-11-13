def validar_sitio(data):
    """
    Valida los campos de un sitio histórico.
    Devuelve una lista de errores (vacía si no hay errores)
    """
    errores = []

    # Campos obligatorios
    for campo in [
        "nombre",
        "descripcion_breve",
        "ciudad",
        "provincia",
        "estado_conservacion",
        "categoria",
    ]:
        if not data.get(campo):
            errores.append(f"El campo '{campo}' es obligatorio.")

    # Validaciones numéricas
    try:
        data["latitud"] = float(data.get("latitud", 0))
    except ValueError:
        errores.append("Latitud inválida.")

    try:
        data["longitud"] = float(data.get("longitud", 0))
    except ValueError:
        errores.append("Longitud inválida.")

    try:
        data["anio_inauguracion"] = int(data.get("anio_inauguracion", 0))
    except ValueError:
        errores.append("Año de inauguración inválido.")

    return errores
