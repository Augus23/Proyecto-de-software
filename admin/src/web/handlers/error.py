from flask import render_template
from dataclasses import dataclass


@dataclass
class HTTPError:
    code: int
    message: str
    description: str


def not_found(e):
    error = HTTPError(
        code=404,
        message="No encontrada",
        description="Lo sentimos, la página que buscas no existe.",
    )
    return render_template("error.html", error=error), 404


def unauthorized(e):
    error = HTTPError(
        401, "No autorizado", "No tienes permisos para acceder a esta página."
    )
    return render_template("error.html", error=error), 401


def internal_error(e):
    error = HTTPError(
        500, "Error interno", "Ha ocurrido un error inesperado en el servidor."
    )
    return render_template("error.html", error=error), 500
