GOOGLE_CLIENT_ID = (
    "42112212154-ib9o7e10mqo0rl034cpp17gg5e8jo80g.apps.googleusercontent.com"
)
GOOGLE_CLIENT_SECRET = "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"
PORTAL_URL = "http://localhost:5173"

# Sesión (necesaria para OAuth)
SESSION_TYPE = "filesystem"
SESSION_PERMANENT = True
PERMANENT_SESSION_LIFETIME = "86400"

# URLs de callback para Google OAuth
GOOGLE_CALLBACK_URL = "http://localhost:5000/api/auth/google/callback"
GOOGLE_CALLBACK_URL_ALT = "http://127.0.0.1:5000/api/auth/google/callback"
