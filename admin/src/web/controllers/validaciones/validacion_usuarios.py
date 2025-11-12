import re

EMAIL_RE = re.compile(r"[^@]+@[^@]+\.[^@]+")


def _normalize_email(email: str | None) -> str | None:
    return email.strip().lower() if email else None


def role_exists(role_value, auth) -> int | None:
    # valida solo existencia del rol
    if role_value is None:
        return None
    rid = str(role_value).strip()
    role_ids = {str(r.id) for r in auth.list_roles()}
    return int(rid) if rid in role_ids else None


def validate_create_user(data: dict, auth, min_password_len: int = 2):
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
    """Retorna (user, None) si existe;
    (None, 'Usuario no encontrado.') si no."""
    user = auth.get_user_by_id(user_id)
    return (user, None) if user else (None, "Usuario no encontrado.")
