"""Constantes de configuración (mover secretos a variables de entorno
en producción)."""

# Google OAuth
GOOGLE_CLIENT_ID = (
    "42112212154-ib9o7e10mqo0rl034cpp17gg5e8jo80g.apps.googleusercontent.com"
)
GOOGLE_CLIENT_SECRET = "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"

# Portal (producción) y fallback desarrollo
PORTAL_URL = "https://grupo07.proyecto2025.linti.unlp.edu.ar"
PORTAL_URL_DEV = "http://localhost:5173"

# Sesión
SESSION_TYPE = "filesystem"
SESSION_PERMANENT = True
PERMANENT_SESSION_LIFETIME = 86400

GOOGLE_CALLBACK_URL = (
    "https://admin-grupo07.proyecto2025.linti.unlp.edu.ar"
    "/api/auth/google/callback"
)
