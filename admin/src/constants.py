GOOGLE_CLIENT_ID = (
    "42112212154-ib9o7e10mqo0rl034cpp17gg5e8jo80g.apps.googleusercontent.com"
)
GOOGLE_CLIENT_SECRET = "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"
PORTAL_URL = "https://grupo07.proyecto2025.linti.unlp.edu.ar"

# Sesión (necesaria para OAuth)
SESSION_TYPE = "filesystem"
SESSION_PERMANENT = True
PERMANENT_SESSION_LIFETIME = "86400"

# URLs de callback para Google OAuth
GOOGLE_CALLBACK_URL = "https://admin-grupo07.proyecto2025.linti.unlp.edu.ar/api/auth/google/callback"
GOOGLE_CALLBACK_URL_ALT = "https://admin-grupo07.proyecto2025.linti.unlp.edu.ar/api/auth/google/callback"
