from flask import redirect, session as flask_session, request
from authlib.integrations.flask_client import OAuth
from src.web.config import GOOGLE_CLIENT_ID, GOOGLE_CLIENT_SECRET, PORTAL_URL
from . import bp

oauth = OAuth()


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
    """Inicia el flujo de autenticación con Google OAuth."""
    redirect_uri = request.host_url.rstrip("/") + "/api/auth/google/callback"
    redirect_to = request.args.get("redirect", "/")
    flask_session["redirect_after_login"] = redirect_to
    return oauth.google.authorize_redirect(redirect_uri)


@bp.get("/google/callback")
def google_callback():
    """Callback de Google OAuth - crea usuario y guarda en sesión."""
    from src.core.database import db
    from src.core.auth.user import User
    from datetime import datetime, timezone

    try:
        token = oauth.google.authorize_access_token()
        user_info = token.get("userinfo")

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
                name=user_info.get("name") or user_info["email"].split("@")[0],
                avatar=user_info.get("picture"),
                surname=None,
                _password=None,
                is_admin=False,
                active=True,
                role_id=None,
            )
            db.session.add(user)
        else:
            user.name = user_info.get("name") or user.name
            user.avatar = user_info.get("picture")
            user.updated_at = datetime.now(timezone.utc)

        db.session.commit()

        # Guardar en sesión
        flask_session["public_user_id"] = user.id

        redirect_to = flask_session.pop("redirect_after_login", "/")
        return redirect(f"{PORTAL_URL}{redirect_to}")

    except Exception as e:
        print(f"Error en Google callback: {e}")
        return redirect(f"{PORTAL_URL}/?error=auth_failed")
