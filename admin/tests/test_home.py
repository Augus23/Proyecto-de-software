from flask import url_for
from src.web import create_app
import warnings

warnings.filterwarnings(
    "ignore",
    category=DeprecationWarning,
    module="flask_session.filesystem.filesystem",
)


app = create_app()
app.testing = True
client = app.test_client()


def test_home():
    """Prueba que la página de inicio se cargue correctamente.

    Verifica que:
    - La ruta '/' responda con código 200.
    - La respuesta contenga la URL del logo.

    Assertions:
        - Status code debe ser 200.
        - La URL del logo debe estar presente en el HTML.
    """
    resp = client.get("/")
    assert resp.status_code == 200

    with app.test_request_context():
        logo_url = url_for("static", filename="images/logo.png")

    assert logo_url.encode() in resp.data
