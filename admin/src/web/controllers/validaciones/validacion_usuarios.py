import re

EMAIL_RE = re.compile(r"[^@]+@[^@]+\.[^@]+")


def _normalize_email(email: str | None) -> str | None:
    """Normaliza un email.

    Convierte a minúsculas y elimina espacios en blanco.

    Args:
        email (str | None): Email de entrada (puede ser None).

    Returns:
        str | None: Email normalizado o None si no se recibió valor.
    """
    return email.strip().lower() if email else None


def role_exists(role_value, auth) -> int | None:
    """Verifica si un rol existe.

    Comprueba que el identificador de rol provisto exista en el sistema.

    Args:
        role_value (Any): Valor del rol recibido (string o numérico).
        auth: Módulo/servicio de autenticación que expone list_roles().

    Returns:
        int | None: ID de rol válido (int) si existe; de lo contrario, None.
    """
    # valida solo existencia del rol
    if role_value is None:
        return None
    rid = str(role_value).strip()
    role_ids = {str(r.id) for r in auth.list_roles()}
    return int(rid) if rid in role_ids else None


def validate_create_user(data: dict, auth, min_password_len: int = 2):
    """Valida y normaliza datos para crear un usuario.

    Revisa campos requeridos, formato de email, unicidad de email,
    existencia de rol y longitud mínima de contraseña. También normaliza
    nombre, apellido y email.

    Args:
        data (dict): Datos del formulario de creación.
        auth: Servicio que expone list_users(email=...) y list_roles().
        min_password_len (int, optional): Longitud mínima de contraseña.
            Por defecto 2 (mantiene regla actual).

    Returns:
        tuple[dict | None, str | None]:
        - dict normalizado listo para persistir si es válido, o None.
        - str con mensaje de error si hay problemas, o None si no hay error.
    """
    required = ["name", "surname", "email", "password", "role_id"]
    for f in required:
        if not data.get(f):
            return None, "Todos los campos son obligatorios."

    cleaned = {
        "name": data["name"].strip(),
        "surname": data["surname"].strip(),
    }

    email = _normalize_email(data["email"])
    if not EMAIL_RE.match(email or ""):
        return None, "El formato del email no es válido."
    if auth.list_users(email=email):
        return None, "El email ya está en uso."
    cleaned["email"] = email

    pwd = data["password"] or ""
    if len(pwd) < min_password_len:
        return (
            None,
            f"La contraseña debe tener al menos{min_password_len} caracteres.",
        )
    cleaned["password"] = pwd

    rid = role_exists(data.get("role_id"), auth)
    if rid is None:
        return None, "Rol inválido."
    cleaned["role_id"] = rid

    if "active" in data:
        v = str(data["active"]).strip().lower()
        cleaned["active"] = True if v in ("si", "true", "1", "yes") else False

    return cleaned, None


def validate_update_user(
    data: dict, user_id: int, auth, min_password_len: int = 2
):
    """Valida y normaliza datos para actualizar un usuario.

    Permite campos parciales. Verifica formato y unicidad de email (excluye
    al propio usuario), existencia de rol y normaliza campos básicos.
    La contraseña no exige longitud mínima distinta a la actual.

    Args:
        data (dict): Datos del formulario de actualización (parciales).
        user_id (int): Identificador del usuario a actualizar.
        auth: Servicio que expone list_users(email=...) y list_roles().
        min_password_len (int, optional): Longitud mínima de contraseña.
            Por defecto 2 (mantiene regla actual).

    Returns:
        tuple[dict | None, str | None]:
        - dict con los campos validados/normalizados a actualizar, o None.
        - str con mensaje de error si hay problemas, o None si no hay error.
    """
    cleaned = {}

    if "email" in data and data["email"].strip():
        email = _normalize_email(data["email"])
        if not EMAIL_RE.match(email or ""):
            return None, "El formato del email no es válido."
        existing = auth.list_users(email=email)
        if existing and existing[0].id != user_id:
            return None, "El email ya está en uso."
        cleaned["email"] = email

    if "name" in data and data["name"].strip():
        cleaned["name"] = data["name"].strip()
    if "surname" in data and data["surname"].strip():
        cleaned["surname"] = data["surname"].strip()

    if "password" in data and data["password"]:
        cleaned["password"] = data["password"]

    if "role_id" in data and str(data["role_id"]).strip() != "":
        rid = role_exists(data["role_id"], auth)
        if rid is None:
            return None, "Rol inválido."
        cleaned["role_id"] = rid

    if "active" in data:
        v = str(data["active"]).strip().lower()
        if v in ("si", "true", "1", "yes"):
            cleaned["active"] = True
        elif v in ("no", "false", "0"):
            cleaned["active"] = False
        else:
            return None, "Valor inválido para 'active'."

    return cleaned, None


def validate_list_filters(filtros: dict, per_page: int):
    """Valida y prepara filtros para el listado de usuarios.

    Solo valida la dirección de orden (asc/desc) y la página; el resto
    se deja tal cual, eliminando claves vacías y retirando page/order de
    los filtros que se enviarán a la consulta.

    Args:
        filtros (dict): Diccionario de filtros provenientes de la querystring.
        per_page (int): Cantidad de registros por página configurada.

    Returns:
        tuple[dict, int, str, int, int, list[str]]:
            - dict: Filtros limpios (sin page/order y sin valores vacíos).
            - int: Número de página (>= 1).
            - str: Dirección de orden ('asc' o 'desc').
            - int: Límite por página (per_page).
            - int: Offset calculado.
            - list[str]: Lista de mensajes de error de validación (si los hay).
    """
    """
    Retorna: (clean_filters, page, order, limit, offset, errors)
    Solo valida dirección de orden (asc|desc) y page; deja el resto igual.
    """
    filtros_validos = {"email", "active", "role_id", "order", "page"}
    filtros_invalidos = set(filtros) - filtros_validos
    errors = []
    if filtros_invalidos:
        errors.append(f"Filtro inválido: {', '.join(filtros_invalidos)}")
        # limpiar los que no sean válidos
        filtros = {k: v for k, v in filtros.items() if k in filtros_validos}

    # page
    page = 1
    p = filtros.get("page")
    try:
        if p is not None:
            page = max(1, int(p))
    except Exception:
        errors.append("Página inválida; se usará 1.")
        page = 1

    # order
    order = str(filtros.get("order", "asc")).lower()
    if order not in ("asc", "desc"):
        errors.append("Orden inválido; se usará orden ascendente.")
        order = "asc"

    # limpiar filtros vacíos y quitar page/order del dict a pasar a la query
    clean = {
        k: v
        for k, v in filtros.items()
        if v != "" and k not in ("order", "page")
    }

    limit = int(per_page)
    offset = (page - 1) * limit
    return clean, page, order, limit, offset, errors


def require_user(user_id, auth):
    """Obtiene un usuario y valida su existencia.

    Args:
        user_id (int): Identificador del usuario a buscar.
        auth: Servicio de autenticación que expone get_user_by_id().

    Returns:
        tuple[Any | None, str | None]:
            - Usuario encontrado (objeto) y None si existe.
            - None y mensaje "Usuario no encontrado." si no existe.
    """
    """Retorna (user, None) si existe;
    (None, 'Usuario no encontrado.') si no."""
    user = auth.get_user_by_id(user_id)
    return (user, None) if user else (None, "Usuario no encontrado.")
