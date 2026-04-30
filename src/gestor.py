"""
gestor.py — Controlador principal del sistema Software FJ.
Software FJ — Sistema de Gestión Integral
"""

from typing import Dict, Optional

from cliente import Cliente
from servicio import Servicio
from reserva import Reserva, EstadoReserva
from excepciones import (
    ClienteInvalidoError,
    ParametroFaltanteError,
    ReservaInvalidaError,
    ServicioNoDisponibleError,
    SoftwareFJError,
)
from logger import log


class GestorSoftwareFJ:
    """
    Controlador principal que administra las colecciones de
    clientes, servicios y reservas en memoria (sin base de datos).
    """

    def __init__(self):
        self._clientes: Dict[str, Cliente] = {}
        self._servicios: Dict[str, Servicio] = {}
        self._reservas: Dict[str, Reserva] = {}
        log.info("═══ Sistema Software FJ iniciado correctamente ═══")

    # ── Gestión de Clientes ────────────────────────────────────────────
    def registrar_cliente(
        self,
        nombre: str,
        email: str,
        telefono: str,
        empresa: Optional[str] = None,
        vip: bool = False,
    ) -> Cliente:
        """
        Crea y registra un nuevo cliente.
        Lanza ClienteInvalidoError o ParametroFaltanteError ante datos inválidos.
        """
        try:
            cliente = Cliente(nombre, email, telefono, empresa, vip)
            self._clientes[cliente.id] = cliente
            log.info(f"Cliente registrado: {cliente.nombre} [{cliente.id}]")
            return cliente
        except (ClienteInvalidoError, ParametroFaltanteError):
            raise
        except Exception as exc:
            log.critico(f"Error inesperado registrando cliente '{nombre}': {exc}")
            raise ClienteInvalidoError("general", str(exc)) from exc

    def obtener_cliente(self, cliente_id: str) -> Cliente:
        """Busca un cliente por ID. Lanza SoftwareFJError si no existe."""
        try:
            return self._clientes[cliente_id]
        except KeyError as exc:
            raise SoftwareFJError(
                f"Cliente '{cliente_id}' no encontrado", "ERR_NOT_FOUND"
            ) from exc

    def listar_clientes(self) -> None:
        """Imprime todos los clientes registrados."""
        if not self._clientes:
            print("  (sin clientes registrados)")
            return
        for c in self._clientes.values():
            print(c.describir())
            print("-" * 50)

    # ── Gestión de Servicios ───────────────────────────────────────────
    def registrar_servicio(self, servicio: Servicio) -> Servicio:
        """
        Registra un servicio ya instanciado.
        Lanza ServicioNoDisponibleError si el servicio está en estado inválido.
        """
        try:
            if not servicio.validar():
                raise ServicioNoDisponibleError(
                    servicio.nombre, "El servicio no supera la validación de estado"
                )
            self._servicios[servicio.id] = servicio
            log.info(f"Servicio registrado: {servicio.nombre} [{servicio.id}]")
            return servicio
        except SoftwareFJError:
            raise
        except Exception as exc:
            log.error(f"Error registrando servicio: {exc}")
            raise ServicioNoDisponibleError("desconocido", str(exc)) from exc

    def obtener_servicio(self, servicio_id: str) -> Servicio:
        """Busca un servicio por ID. Lanza SoftwareFJError si no existe."""
        try:
            return self._servicios[servicio_id]
        except KeyError as exc:
            raise SoftwareFJError(
                f"Servicio '{servicio_id}' no encontrado", "ERR_NOT_FOUND"
            ) from exc

    def listar_servicios(self) -> None:
        """Imprime todos los servicios registrados."""
        if not self._servicios:
            print("  (sin servicios registrados)")
            return
        for s in self._servicios.values():
            print(s.describir())
            print("-" * 50)

    # ── Gestión de Reservas ────────────────────────────────────────────
    def crear_reserva(
        self,
        cliente: Cliente,
        servicio: Servicio,
        duracion_horas: float,
        **kwargs,
    ) -> Reserva:
        """
        Crea una nueva reserva en estado PENDIENTE.
        Los parámetros adicionales (**kwargs) se delegan al servicio.
        """
        try:
            reserva = Reserva(cliente, servicio, duracion_horas, **kwargs)
            self._reservas[reserva.id] = reserva
            log.info(f"Reserva creada: [{reserva.id}]")
            return reserva
        except SoftwareFJError:
            raise
        except Exception as exc:
            log.critico(f"Error crítico creando reserva: {exc}")
            raise ReservaInvalidaError(str(exc)) from exc

    def obtener_reserva(self, reserva_id: str) -> Reserva:
        """Busca una reserva por ID. Lanza SoftwareFJError si no existe."""
        try:
            return self._reservas[reserva_id]
        except KeyError as exc:
            raise SoftwareFJError(
                f"Reserva '{reserva_id}' no encontrada", "ERR_NOT_FOUND"
            ) from exc

    def listar_reservas(self) -> None:
        """Imprime todas las reservas registradas."""
        if not self._reservas:
            print("  (sin reservas registradas)")
            return
        for r in self._reservas.values():
            print(r.describir())
            print("-" * 50)

    # ── Reporte resumen ────────────────────────────────────────────────
    def reporte_resumen(self) -> str:
        """Genera un resumen estadístico del estado actual del sistema."""
        total_confirmadas = sum(
            1 for r in self._reservas.values()
            if r.estado == EstadoReserva.CONFIRMADA
        )
        ingresos = sum(
            r.costo_total
            for r in self._reservas.values()
            if r.costo_total and r.estado in (
                EstadoReserva.CONFIRMADA, EstadoReserva.COMPLETADA
            )
        )
        return (
            f"\n{'═' * 60}\n"
            f"  RESUMEN SOFTWARE FJ\n"
            f"{'═' * 60}\n"
            f"  Clientes registrados : {len(self._clientes)}\n"
            f"  Servicios activos    : {len(self._servicios)}\n"
            f"  Total reservas       : {len(self._reservas)}\n"
            f"  Reservas confirmadas : {total_confirmadas}\n"
            f"  Ingresos estimados   : ${ingresos:,.0f} COP\n"
            f"{'═' * 60}"
        )
