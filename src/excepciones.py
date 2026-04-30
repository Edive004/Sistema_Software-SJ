"""
excepciones.py — Jerarquía de excepciones personalizadas del sistema.
Software FJ — Sistema de Gestión Integral
"""

import datetime
from typing import Any


class SoftwareFJError(Exception):
    """Excepción base del sistema Software FJ."""

    def __init__(self, mensaje: str, codigo: str = "ERR_GENERAL"):
        super().__init__(mensaje)
        self.codigo = codigo
        self.timestamp = datetime.datetime.now()

    def __str__(self) -> str:
        return f"[{self.codigo}] {super().__str__()}"


class ClienteInvalidoError(SoftwareFJError):
    """Se lanza cuando un dato del cliente no supera la validación."""

    def __init__(self, campo: str, valor: Any):
        super().__init__(
            f"Dato inválido en campo '{campo}': '{valor}'",
            "ERR_CLIENTE"
        )
        self.campo = campo
        self.valor = valor


class ServicioNoDisponibleError(SoftwareFJError):
    """Se lanza cuando un servicio no puede atender la solicitud."""

    def __init__(self, nombre_servicio: str, razon: str = ""):
        super().__init__(
            f"Servicio '{nombre_servicio}' no disponible. {razon}".strip(),
            "ERR_SERVICIO"
        )
        self.nombre_servicio = nombre_servicio
        self.razon = razon


class ReservaInvalidaError(SoftwareFJError):
    """Se lanza cuando los datos o el estado de una reserva son incorrectos."""

    def __init__(self, detalle: str):
        super().__init__(f"Reserva inválida: {detalle}", "ERR_RESERVA")
        self.detalle = detalle


class CapacidadExcedidaError(SoftwareFJError):
    """Se lanza cuando se solicita más capacidad de la disponible."""

    def __init__(self, recurso: str, maximo: int, solicitado: int):
        super().__init__(
            f"Capacidad excedida en '{recurso}': máximo {maximo}, solicitado {solicitado}",
            "ERR_CAPACIDAD"
        )
        self.recurso = recurso
        self.maximo = maximo
        self.solicitado = solicitado


class ParametroFaltanteError(SoftwareFJError):
    """Se lanza cuando falta un parámetro obligatorio."""

    def __init__(self, parametro: str):
        super().__init__(
            f"Parámetro requerido faltante: '{parametro}'",
            "ERR_PARAM"
        )
        self.parametro = parametro


class OperacionNoPermitidaError(SoftwareFJError):
    """Se lanza cuando se intenta una operación inválida según el estado actual."""

    def __init__(self, operacion: str, razon: str):
        super().__init__(
            f"Operación '{operacion}' no permitida: {razon}",
            "ERR_OPERACION"
        )
        self.operacion = operacion
        self.razon = razon


class CalculoInconsistenteError(SoftwareFJError):
    """Se lanza cuando un cálculo produce un resultado inválido o inconsistente."""

    def __init__(self, detalle: str):
        super().__init__(f"Error de cálculo: {detalle}", "ERR_CALCULO")
        self.detalle = detalle
