"""
reserva.py — Clase Reserva: integra cliente, servicio, duración y estado.
Software FJ — Sistema de Gestión Integral
"""

import datetime
from enum import Enum
from typing import Any, Dict, Optional

from entidad_base import EntidadBase
from cliente import Cliente
from servicio import EstadoServicio, Servicio
from excepciones import (
    CalculoInconsistenteError,
    OperacionNoPermitidaError,
    ParametroFaltanteError,
    ReservaInvalidaError,
    ServicioNoDisponibleError,
    SoftwareFJError,
)
from logger import log


class EstadoReserva(Enum):
    PENDIENTE  = "pendiente"
    CONFIRMADA = "confirmada"
    CANCELADA  = "cancelada"
    COMPLETADA = "completada"


class Reserva(EntidadBase):
    """
    Integra un Cliente con un Servicio para gestionar una reserva completa.
    Maneja el ciclo de vida: PENDIENTE → CONFIRMADA → COMPLETADA / CANCELADA.
    Cada transición aplica manejo robusto de excepciones y registro en log.
    """

    def __init__(
        self,
        cliente: Cliente,
        servicio: Servicio,
        duracion_horas: float,
        **parametros: Any,
    ):
        try:
            super().__init__(f"Reserva-{cliente.id}-{servicio.id}")
        except Exception as exc:
            raise ReservaInvalidaError(str(exc)) from exc

        # Validaciones de integridad
        if not isinstance(cliente, Cliente):
            raise ReservaInvalidaError("El cliente no es una instancia válida de Cliente")
        if not isinstance(servicio, Servicio):
            raise ReservaInvalidaError("El servicio no es una instancia válida de Servicio")
        if not cliente.validar():
            raise ReservaInvalidaError(
                f"El cliente [{cliente.id}] está inactivo o en estado inválido"
            )
        if not servicio.esta_disponible():
            raise ServicioNoDisponibleError(
                servicio.nombre,
                f"Estado actual: {servicio.estado.value}"
            )

        # Delegar validación de parámetros al servicio (polimorfismo)
        servicio.validar_parametros(duracion_horas=duracion_horas, **parametros)

        # Estado interno
        self._cliente: Cliente              = cliente
        self._servicio: Servicio            = servicio
        self._duracion_horas: float         = float(duracion_horas)
        self._parametros: Dict[str, Any]    = parametros
        self._estado: EstadoReserva         = EstadoReserva.PENDIENTE
        self._fecha_reserva: datetime.datetime = datetime.datetime.now()
        self._fecha_inicio: Optional[datetime.datetime] = None
        self._costo_calculado: Optional[float]          = None
        self._desglose: Optional[Dict[str, float]]      = None
        self._motivo_cancelacion: Optional[str]         = None

        # Vincular al cliente
        cliente.agregar_reserva(self._id)

    # ── Propiedades ────────────────────────────────────────────────────
    @property
    def estado(self) -> EstadoReserva:
        return self._estado

    @property
    def cliente(self) -> Cliente:
        return self._cliente

    @property
    def servicio(self) -> Servicio:
        return self._servicio

    @property
    def duracion_horas(self) -> float:
        return self._duracion_horas

    @property
    def costo_total(self) -> Optional[float]:
        return self._costo_calculado

    @property
    def desglose(self) -> Optional[Dict[str, float]]:
        return dict(self._desglose) if self._desglose else None

    # ── Ciclo de vida ──────────────────────────────────────────────────
    def confirmar(self, fecha_inicio: Optional[datetime.datetime] = None) -> None:
        """
        Confirma la reserva, calcula el costo con desglose completo
        y bloquea el servicio (estado OCUPADO).
        """
        try:
            if self._estado != EstadoReserva.PENDIENTE:
                raise OperacionNoPermitidaError(
                    "confirmar",
                    f"Estado actual '{self._estado.value}' — se requiere 'pendiente'"
                )

            # Calcular costo con sobrecarga: descuento VIP + IVA
            descuento = self._cliente.descuento_vip
            self._desglose = self._servicio.calcular_costo_con_impuestos(
                self._duracion_horas,
                descuento=descuento,
                **self._parametros,
            )
            self._costo_calculado = self._desglose["total"]
            self._fecha_inicio    = fecha_inicio or datetime.datetime.now()
            self._estado          = EstadoReserva.CONFIRMADA
            self._servicio.cambiar_estado(EstadoServicio.OCUPADO)

            log.info(
                f"Reserva {self._id} CONFIRMADA | "
                f"Cliente: {self._cliente.nombre} | "
                f"Servicio: {self._servicio.nombre} | "
                f"Total: ${self._costo_calculado:,.0f}"
            )

        except (OperacionNoPermitidaError, CalculoInconsistenteError):
            raise
        except SoftwareFJError:
            raise
        except Exception as exc:
            log.critico(f"Error inesperado confirmando reserva {self._id}: {exc}")
            raise ReservaInvalidaError(str(exc)) from exc

    def cancelar(self, motivo: str = "Sin motivo especificado") -> None:
        """
        Cancela la reserva si está en estado PENDIENTE o CONFIRMADA.
        Libera el servicio y desvincula al cliente.
        """
        try:
            if self._estado in (EstadoReserva.CANCELADA, EstadoReserva.COMPLETADA):
                raise OperacionNoPermitidaError(
                    "cancelar",
                    f"No se puede cancelar una reserva en estado '{self._estado.value}'"
                )
            self._estado                = EstadoReserva.CANCELADA
            self._motivo_cancelacion    = motivo
            self._servicio.cambiar_estado(EstadoServicio.DISPONIBLE)
            self._cliente.quitar_reserva(self._id)

            log.warning(f"Reserva {self._id} CANCELADA | Motivo: {motivo}")

        except OperacionNoPermitidaError:
            raise
        except Exception as exc:
            log.error(f"Error al cancelar reserva {self._id}: {exc}")
            raise ReservaInvalidaError(str(exc)) from exc

    def completar(self) -> None:
        """
        Marca la reserva como completada.
        Solo es posible desde el estado CONFIRMADA.
        """
        try:
            if self._estado != EstadoReserva.CONFIRMADA:
                raise OperacionNoPermitidaError(
                    "completar",
                    "Solo se pueden completar reservas en estado 'confirmada'"
                )
            self._estado = EstadoReserva.COMPLETADA
            self._servicio.cambiar_estado(EstadoServicio.DISPONIBLE)
            self._cliente.quitar_reserva(self._id)

            log.info(f"Reserva {self._id} COMPLETADA correctamente")

        except OperacionNoPermitidaError:
            raise
        except Exception as exc:
            raise ReservaInvalidaError(str(exc)) from exc

    # ── Interfaz abstracta ─────────────────────────────────────────────
    def describir(self) -> str:
        estado_str = self._estado.value.upper()
        costo_str  = (
            f"${self._costo_calculado:,.0f}" if self._costo_calculado else "Por calcular"
        )
        desc = (
            f"Reserva [{self._id}] — {estado_str}\n"
            f"  Cliente:  {self._cliente.nombre} ({self._cliente.email})\n"
            f"  Servicio: {self._servicio.nombre}\n"
            f"  Duración: {self._duracion_horas}h | Costo total: {costo_str}"
        )
        if self._desglose:
            desc += (
                f"\n  Desglose: Subtotal ${self._desglose['subtotal']:,.0f} | "
                f"Descuento ${self._desglose['descuento']:,.0f} | "
                f"IVA ${self._desglose['iva']:,.0f}"
            )
        if self._motivo_cancelacion:
            desc += f"\n  Motivo cancelación: {self._motivo_cancelacion}"
        return desc

    def validar(self) -> bool:
        return (
            self._cliente.validar()
            and self._servicio.validar()
            and self._duracion_horas > 0
        )
