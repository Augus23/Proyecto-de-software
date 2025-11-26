from flask import (
    Blueprint,
    redirect,
    session as flask_session,
    make_response,
    request,
    current_app,
)
from authlib.integrations.flask_client import OAuth
from src.web.config import GOOGLE_CLIENT_ID, GOOGLE_CLIENT_SECRET, PORTAL_URL

oauth = OAuth()

bp = Blueprint("api_auth_google", __name__, url_prefix="/api/auth")


def init_oauth(app):
    """Inicializa OAuth con las credenciales de Google.

    Configura el cliente OAuth para Google con las credenciales
    y metadatos necesarios para la autenticación.

    Args:
        app: Instancia de la aplicación Flask.
    """
    oauth.init_app(app)
    oauth.register(
        name="google",
        client_id=GOOGLE_CLIENT_ID,
        client_secret=GOOGLE_CLIENT_SECRET,
        server_metadata_url=(
            "https://accounts.google.com/.well-known/openid-configuration"
        ),
        client_kwargs={"scope": "openid email profile"},
    )


@bp.get("/google")
def google_login():
    """Inicia el flujo de autenticación con Google.

    Guarda la ruta de redirección en la sesión y redirige al usuario
    a la página de autenticación de Google OAuth.

    Returns:
        Response: Redirección a Google OAuth o error 302 si falla.
    """
    try:
        redirect_after = request.args.get("redirect", "/")
        flask_session["redirect_after_login"] = redirect_after

        redirect_uri = (
            "https://admin-grupo07.proyecto2025.linti.unlp.edu.ar"
            "/api/auth/google/callback"
        )
        return oauth.google.authorize_redirect(redirect_uri)

    except Exception as e:
        print(f"❌ Error iniciando OAuth: {e}")
        return redirect(f"{PORTAL_URL}/?error=login_failed"), 302


@bp.get("/google/callback")
def google_callback():
    """Callback de Google OAuth - crea usuario y guarda en sesión.

    Procesa la respuesta de Google OAuth, crea o actualiza el usuario
    en la base de datos, establece la sesión y configura las cookies
    necesarias para mantener la autenticación.

    Returns:
        Response: Redirección al portal con sesión establecida
        o error 302 si falla la autenticación.
    """
    from src.core.database import db
    from src.core.auth.user import User
    from datetime import datetime, timezone

    try:
        token = oauth.google.authorize_access_token()
        user_info = token.get("userinfo")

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

        user = (
            db.session.query(User)
            .filter_by(google_id=user_info["sub"])
            .first()
        )

        if not user:
            user = User(
                google_id=user_info["sub"],
                email=user_info["email"],
                name=given,
                avatar=user_info.get("picture"),
                surname=family,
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

        flask_session.permanent = True
        flask_session["public_user_id"] = user.id
        flask_session.modified = True

        redirect_to = flask_session.pop("redirect_after_login", "/")
        response = make_response(redirect(f"{PORTAL_URL}{redirect_to}"))

        # ✅ AGREGADO: Eliminar cookie del dominio específico
        response.set_cookie(
            "session",
            value="",
            domain="admin-grupo07.proyecto2025.linti.unlp.edu.ar",
            path="/",
            expires=0,
        )

        # ✅ AGREGADO: Forzar cookie con dominio compartido
        session_cookie = request.cookies.get("session")
        if session_cookie:
            response.set_cookie(
                "session",
                value=session_cookie,
                domain=".proyecto2025.linti.unlp.edu.ar",
                path="/",
                secure=True,
                httponly=True,
                samesite="Lax",
                max_age=86400,
            )

        current_app.session_interface.save_session(
            current_app, flask_session, response
        )

        return response

    except Exception as e:
        print(f"❌ Error en OAuth callback: {e}")
        import traceback

        traceback.print_exc()
        return redirect(f"{PORTAL_URL}/?error=auth_failed"), 302
