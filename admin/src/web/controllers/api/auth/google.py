from flask import Blueprint, redirect, session as flask_session, make_response
from authlib.integrations.flask_client import OAuth
from src.web.config import GOOGLE_CLIENT_ID, GOOGLE_CLIENT_SECRET, PORTAL_URL

oauth = OAuth()

bp = Blueprint("api_auth_google", __name__, url_prefix="/api/auth")


def init_oauth(app):
    """Inicializa OAuth con las credenciales de Google."""
    oauth.init_app(app)
    oauth.register(
        name="google",
        client_id=GOOGLE_CLIENT_ID,
        client_secret=GOOGLE_CLIENT_SECRET,
        server_metadata_url=(
            "https://accounts.google.com/" ".well-known/openid-configuration"
        ),
        client_kwargs={"scope": "openid email profile"},
    )


@bp.get("/google")
def google_login():
    """Inicia el flujo de autenticación con Google."""
    from flask import request

    # Guardar la URL de redirect en la sesión
    redirect_after = request.args.get("redirect", "/")
    flask_session["redirect_after_login"] = redirect_after

    redirect_uri = "http://localhost:5000/api/auth/google/callback"
    return oauth.google.authorize_redirect(redirect_uri)


@bp.get("/google/callback")
def google_callback():
    """Callback de Google OAuth - crea usuario y guarda en sesión."""
    from src.core.database import db
    from src.core.auth.user import User
    from datetime import datetime, timezone
    from flask import current_app

    try:
        token = oauth.google.authorize_access_token()
        user_info = token.get("userinfo")

        # Normalizar nombre y apellido
        full_name = user_info.get("name") or ""
        given = user_info.get("given_name")
        family = user_info.get("family_name")

        if not given:
            if full_name:
                given = full_name.split()[0]
            else:
                given = user_info["email"].split("@")[0]

        if family is None and full_name:
            parts = full_name.split()
            family = parts[-1] if len(parts) > 1 else None

        # Crear o actualizar usuario público
        user = (
            db.session.query(User)
            .filter_by(google_id=user_info["sub"])
            .first()
        )

        if not user:
            user = User(
                google_id=user_info["sub"],
                email=user_info["email"],
                name=given,  # ← nombre
                avatar=user_info.get("picture"),
                surname=family,  # ← apellido (puede ser None)
                _password=None,
                is_admin=False,
                active=True,
                role_id=1,
            )
            db.session.add(user)
        else:
            user.name = given or user.name
            if family is not None:
                user.surname = family
            if not user.role_id:
                user.role_id = 1
            user.avatar = user_info.get("picture") or user.avatar
            user.updated_at = datetime.now(timezone.utc)

        db.session.commit()

        # Guardar en sesión
        flask_session.permanent = True
        flask_session["public_user_id"] = user.id
        flask_session.modified = True

        # Crear respuesta y forzar guardado de sesión
        redirect_to = flask_session.pop("redirect_after_login", "/")
        response = make_response(redirect(f"{PORTAL_URL}{redirect_to}"))
        current_app.session_interface.save_session(
            current_app, flask_session, response
        )

        return response

    except Exception as e:
        print(f"Error en Google OAuth: {e}")
        return redirect(f"{PORTAL_URL}/?error=auth_failed")
