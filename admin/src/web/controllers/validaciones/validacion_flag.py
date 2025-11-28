"""
Módulo de validaciones de negocio para las distintas secciones del sistema.

Contiene funciones que encapsulan las reglas de validación
para mantener la lógica separada de las vistas (handlers) y
facilitar el mantenimiento y las pruebas.
"""


def validar_flag_toggle(
    new_value: bool, message: str, flag_value: bool
) -> tuple[bool, str | None]:
    """
    Valida las reglas de negocio al modificar el estado de una flag del
    sistema.

    Se utiliza para verificar los datos enviados desde el formulario de flags,
    garantizando que cumplan las siguientes condiciones:
        - Si se activa la flag, debe existir un mensaje.
        - El mensaje no puede superar los 160 caracteres.
        - No se permite ingresar un mensaje si la flag se mantiene inactiva.

    Args:
        new_value (bool): Valor nuevo de la flag (True si se activa, False
        si se desactiva).
        message (str): Mensaje ingresado en el formulario (puede ser una
        cadena vacía).
        flag_value (bool): Valor actual de la flag antes de aplicar el cambio.

    Returns:
        tuple[bool, str | None]:
            - Un booleano que indica si la validación fue exitosa.
            - Un mensaje de error (str) si la validación falla, o None si es
            válida.
    """
    if new_value and not message:
        return (
            False,
            "Debe ingresar un mensaje antes de activar el mantenimiento.",
        )

    if message and len(message) > 160:
        return False, "El mensaje no puede superar los 160 caracteres."

    if not new_value and not flag_value and message:
        return False, (
            "No puede ingresar un mensaje si no está activando el modo de "
            "mantenimiento."
        )

    return True, None
