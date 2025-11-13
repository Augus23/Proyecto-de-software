"""
Módulo de validaciones para tags.

Contiene todas las validaciones necesarias para la gestión de tags,
incluyendo validación de nombres, slugs y restricciones de eliminación.
"""

from src.core import board


def validar_nombre_requerido(nombre: str) -> None:
    """
    Valida que el nombre no esté vacío.

    Args:
        nombre (str): Nombre del tag a validar.

    Raises:
        ValueError: Si el nombre está vacío.
    """
    if not nombre:
        raise ValueError("Nombre es requerido.")


def validar_longitud_nombre(nombre: str) -> None:
    """
    Valida que el nombre tenga entre 3 y 50 caracteres.

    Args:
        nombre (str): Nombre del tag a validar.

    Raises:
        ValueError: Si el nombre no cumple con la longitud requerida.
    """
    if len(nombre) < 3 or len(nombre) > 50:
        raise ValueError("El nombre debe tener entre 3 y 50 caracteres.")


def validar_nombre_unico(nombre: str, nombre_actual: str = None) -> None:
    """
    Valida que el nombre del tag sea único en el sistema.

    Args:
        nombre (str): Nombre del tag a validar.
        nombre_actual (str, optional): Nombre actual del tag
        (en caso de edición).

    Raises:
        ValueError: Si el nombre ya existe en el sistema.
    """
    if nombre != nombre_actual and board.existe(nombre):
        raise ValueError("El nombre del tag ya existe.")


def validar_slug_generado(slug: str) -> None:
    """
    Valida que se haya podido generar un slug válido.

    Args:
        slug (str): Slug generado a validar.

    Raises:
        ValueError: Si el slug está vacío o es inválido.
    """
    if not slug:
        raise ValueError("No se pudo generar un slug válido.")


def validar_slug_unico(slug: str, slug_actual: str = None) -> None:
    """
    Valida que el slug sea único en el sistema.

    Args:
        slug (str): Slug a validar.
        slug_actual (str, optional): Slug actual del tag (en caso de edición).

    Raises:
        ValueError: Si el slug ya existe en el sistema.
    """
    if slug != slug_actual and board.slug_existe(slug):
        raise ValueError("El slug ya existe. Debe ser único.")


def validar_tag_existe(tag) -> None:
    """
    Valida que el tag exista en el sistema.

    Args:
        tag: Objeto tag a validar.

    Raises:
        ValueError: Si el tag no existe.
    """
    if not tag:
        raise ValueError("Tag inexistente.")


def validar_eliminacion_tag(tag) -> None:
    """
    Valida que un tag pueda ser eliminado.

    Verifica que el tag no esté asociado a sitios activos antes de permitir
    su eliminación.

    Args:
        tag: Objeto tag a validar.

    Raises:
        ValueError: Si el tag está asociado a sitios activos.
    """
    sitios_activos = [
        s for s in tag.sitios if not getattr(s, "eliminado", False)
    ]
    if sitios_activos:
        raise ValueError(
            "No se puede eliminar un tag asociado a sitios activos."
        )


def validar_creacion_tag(nombre: str, slug: str) -> None:
    """
    Valida todos los campos necesarios para crear un tag.

    Args:
        nombre (str): Nombre del tag.
        slug (str): Slug del tag.

    Raises:
        ValueError: Si alguna validación falla.
    """
    validar_nombre_requerido(nombre)
    validar_longitud_nombre(nombre)
    validar_nombre_unico(nombre)
    validar_slug_generado(slug)
    validar_slug_unico(slug)


def validar_edicion_tag(tag, nombre: str, slug: str) -> None:
    """
    Valida todos los campos necesarios para editar un tag.

    Args:
        tag: Objeto tag actual.
        nombre (str): Nuevo nombre del tag.
        slug (str): Nuevo slug del tag.

    Raises:
        ValueError: Si alguna validación falla.
    """
    validar_tag_existe(tag)
    validar_nombre_requerido(nombre)
    validar_longitud_nombre(nombre)
    validar_nombre_unico(nombre, tag.nombre)

    if nombre != tag.nombre:
        validar_slug_generado(slug)
        validar_slug_unico(slug, tag.slug)
