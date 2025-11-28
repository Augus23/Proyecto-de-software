from flask import render_template, jsonify
from dataclasses import dataclass


@dataclass
class HTTPError:
    """Clase de datos para representar errores HTTP.

    Attributes:
        code (int): Código de estado HTTP del error.
        message (str): Mensaje corto del error.
        description (str): Descripción detallada del error.
    """

    code: int
    message: str
    description: str


def not_found(e):
    """Maneja errores 404 - Página no encontrada.

    Renderiza una página HTML personalizada para errores 404.

    Args:
        e: Excepción de error capturada.

    Returns:
        tuple: Tupla con (template renderizado, código HTTP 404).
    """
    error = HTTPError(
        code=404,
        message="No encontrada",
        description="Lo sentimos, la página que buscas no existe.",
    )
    return render_template("error.html", error=error), 404


def unauthorized(e):
    """Maneja errores 401 - No autorizado.

    Renderiza una página HTML personalizada para errores de autorización.

    Args:
        e: Excepción de error capturada.

    Returns:
        tuple: Tupla con (template renderizado, código HTTP 401).
    """
    error = HTTPError(
        401, "No autorizado", "No tienes permisos para acceder a esta página."
    )
    return render_template("error.html", error=error), 401


def internal_error(e):
    """Maneja errores 500 - Error interno del servidor.

    Renderiza una página HTML personalizada para errores del servidor.

    Args:
        e: Excepción de error capturada.

    Returns:
        tuple: Tupla con (template renderizado, código HTTP 500).
    """
    error = HTTPError(
        500, "Error interno", "Ha ocurrido un error inesperado en el servidor."
    )
    return render_template("error.html", error=error), 500


def not_found_error(e):
    """Maneja errores 404 para rutas API.

    Devuelve una respuesta JSON para errores 404 en endpoints de API.

    Args:
        e: Excepción de error capturada.

    Returns:
        tuple: Tupla con (respuesta JSON, código HTTP 404).
    """
    return jsonify({"error": "Recurso no encontrado"}), 404


def unauthorized_error(e):
    """Maneja errores 401 para rutas API.

    Devuelve una respuesta JSON para errores de autorización en API.

    Args:
        e: Excepción de error capturada.

    Returns:
        tuple: Tupla con (respuesta JSON, código HTTP 401).
    """
    return jsonify({"error": "No autorizado"}), 401


def internal_server_error(e):
    """Maneja errores 500 para rutas API.

    Devuelve una respuesta JSON para errores del servidor en API.

    Args:
        e: Excepción de error capturada.

    Returns:
        tuple: Tupla con (respuesta JSON, código HTTP 500).
    """
    return jsonify({"error": "Error interno del servidor"}), 500
