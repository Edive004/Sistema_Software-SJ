"""
╔══════════════════════════════════════════════════════════════════════╗
║           SOFTWARE FJ - SISTEMA DE GESTIÓN INTEGRAL                 ║
║     Gestión de Clientes, Servicios y Reservas                       ║
║     Arquitectura: Orientada a Objetos con Manejo de Excepciones      ║
╚══════════════════════════════════════════════════════════════════════╝
"""

from __future__ import annotations
import os
import re
import math
import uuid
import datetime
from abc import ABC, abstractmethod
from typing import Optional, List, Dict, Any
from enum import Enum

# ══════════════════════════════════════════════════════════════════════
# SECCIÓN 1: SISTEMA DE LOGGING
# ══════════════════════════════════════════════════════════════════════

class Logger:
    """Singleton para registro de eventos y errores en archivo de logs."""

    _instance: Optional["Logger"] = None
    _log_file: str = "software_fj_eventos.log"

    def __new__(cls) -> "Logger":
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def _escribir(self, nivel: str, mensaje: str) -> None:
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        linea = f"[{timestamp}] [{nivel}] {mensaje}\n"
        try:
            with open(self._log_file, "a", encoding="utf-8") as f:
                f.write(linea)
        except OSError as e:
            print(f"[LOGGER-FALLBACK] No se pudo escribir en log: {e}")
        print(linea.strip())

    def info(self, msg: str) -> None:
        self._escribir("INFO   ", msg)

    def warning(self, msg: str) -> None:
        self._escribir("WARNING", msg)

    def error(self, msg: str) -> None:
        self._escribir("ERROR  ", msg)

    def critico(self, msg: str) -> None:
        self._escribir("CRITICO", msg)


log = Logger()


# ══════════════════════════════════════════════════════════════════════
# SECCIÓN 2: EXCEPCIONES PERSONALIZADAS
# ══════════════════════════════════════════════════════════════════════

class SoftwareFJError(Exception):
    """Excepción base del sistema Software FJ."""
    def __init__(self, mensaje: str, codigo: str = "ERR_GENERAL"):
        super().__init__(mensaje)
        self.codigo = codigo
        self.timestamp = datetime.datetime.now()

    def __str__(self) -> str:
        return f"[{self.codigo}] {super().__str__()}"


class ClienteInvalidoError(SoftwareFJError):
    def __init__(self, campo: str, valor: Any):
        super().__init__(
            f"Dato inválido en campo '{campo}': '{valor}'",
            "ERR_CLIENTE"
        )
        self.campo = campo
        self.valor = valor


class ServicioNoDisponibleError(SoftwareFJError):
    def __init__(self, nombre_servicio: str, razon: str = ""):
        super().__init__(
            f"Servicio '{nombre_servicio}' no disponible. {razon}",
            "ERR_SERVICIO"
        )


class ReservaInvalidaError(SoftwareFJError):
    def __init__(self, detalle: str):
        super().__init__(f"Reserva inválida: {detalle}", "ERR_RESERVA")


class CapacidadExcedidaError(SoftwareFJError):
    def __init__(self, recurso: str, maximo: int, solicitado: int):
        super().__init__(
            f"Capacidad excedida en '{recurso}': máximo {maximo}, solicitado {solicitado}",
            "ERR_CAPACIDAD"
        )


class ParametroFaltanteError(SoftwareFJError):
    def __init__(self, parametro: str):
        super().__init__(f"Parámetro requerido faltante: '{parametro}'", "ERR_PARAM")


class OperacionNoPermitidaError(SoftwareFJError):
    def __init__(self, operacion: str, razon: str):
        super().__init__(
            f"Operación '{operacion}' no permitida: {razon}",
            "ERR_OPERACION"
        )


class CalculoInconsistenteError(SoftwareFJError):
    def __init__(self, detalle: str):
        super().__init__(f"Error de cálculo: {detalle}", "ERR_CALCULO")


# ══════════════════════════════════════════════════════════════════════
# SECCIÓN 3: CLASE ABSTRACTA BASE
# ══════════════════════════════════════════════════════════════════════

class EntidadBase(ABC):
    """
    Clase abstracta raíz del sistema.
    Define interfaz común para todas las entidades.
    """

    def __init__(self, nombre: str):
        if not nombre or not isinstance(nombre, str):
            raise ParametroFaltanteError("nombre")
        self._id: str = str(uuid.uuid4())[:8].upper()
        self._nombre: str = nombre.strip()
        self._fecha_creacion: datetime.datetime = datetime.datetime.now()
        self._activo: bool = True

    @property
    def id(self) -> str:
        return self._id

    @property
    def nombre(self) -> str:
        return self._nombre

    @property
    def activo(self) -> bool:
        return self._activo

    @abstractmethod
    def describir(self) -> str:
        """Retorna descripción detallada de la entidad."""
        ...

    @abstractmethod
    def validar(self) -> bool:
        """Valida que la entidad esté en estado consistente."""
        ...

    def desactivar(self) -> None:
        self._activo = False

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(id={self._id}, nombre={self._nombre})"


# ══════════════════════════════════════════════════════════════════════
# SECCIÓN 4: CLASE CLIENTE
# ══════════════════════════════════════════════════════════════════════

class Cliente(EntidadBase):
    """
    Representa un cliente de Software FJ.
    Aplica encapsulación estricta y validaciones robustas.
    """

    _PATTERN_EMAIL = re.compile(r"^[\w.\-+]+@[\w\-]+\.[a-zA-Z]{2,}$")
    _PATTERN_TEL = re.compile(r"^\+?[\d\s\-()]{7,15}$")

    def __init__(self, nombre: str, email: str, telefono: str,
                 empresa: Optional[str] = None, vip: bool = False):
        try:
            super().__init__(nombre)
            self._email: str = self._validar_email(email)
            self._telefono: str = self._validar_telefono(telefono)
            self._empresa: Optional[str] = empresa.strip() if empresa else None
            self._vip: bool = bool(vip)
            self._reservas_activas: List[str] = []   # IDs de reservas
            self._historial: List[str] = []
        except (ClienteInvalidoError, ParametroFaltanteError):
            raise
        except Exception as exc:
            raise ClienteInvalidoError("construcción", str(exc)) from exc

    # ── Validaciones privadas ──────────────────────────────────────────
    def _validar_email(self, email: str) -> str:
        if not email or not isinstance(email, str):
            raise ClienteInvalidoError("email", email)
        email = email.strip().lower()
        if not self._PATTERN_EMAIL.match(email):
            raise ClienteInvalidoError("email", email)
        return email

    def _validar_telefono(self, tel: str) -> str:
        if not tel or not isinstance(tel, str):
            raise ClienteInvalidoError("telefono", tel)
        tel = tel.strip()
        if not self._PATTERN_TEL.match(tel):
            raise ClienteInvalidoError("telefono", tel)
        return tel

    # ── Propiedades (encapsulación) ────────────────────────────────────
    @property
    def email(self) -> str:
        return self._email

    @property
    def telefono(self) -> str:
        return self._telefono

    @property
    def empresa(self) -> Optional[str]:
        return self._empresa

    @property
    def vip(self) -> bool:
        return self._vip

    @property
    def descuento_vip(self) -> float:
        """Retorna factor de descuento: 0.10 para VIP, 0.0 para regular."""
        return 0.10 if self._vip else 0.0

    # ── Interfaz abstracta ─────────────────────────────────────────────
    def describir(self) -> str:
        tipo = "★ VIP" if self._vip else "Regular"
        emp = f" | Empresa: {self._empresa}" if self._empresa else ""
        return (f"Cliente [{self._id}] {self._nombre} — {tipo}{emp}\n"
                f"  Email: {self._email} | Tel: {self._telefono}\n"
                f"  Reservas activas: {len(self._reservas_activas)}")

    def validar(self) -> bool:
        return (bool(self._nombre) and bool(self._email)
                and bool(self._telefono) and self._activo)

    # ── Gestión de reservas ────────────────────────────────────────────
    def agregar_reserva(self, reserva_id: str) -> None:
        if reserva_id not in self._reservas_activas:
            self._reservas_activas.append(reserva_id)
            self._historial.append(f"Reserva {reserva_id} creada")

    def quitar_reserva(self, reserva_id: str) -> None:
        if reserva_id in self._reservas_activas:
            self._reservas_activas.remove(reserva_id)
            self._historial.append(f"Reserva {reserva_id} cancelada/completada")


# ══════════════════════════════════════════════════════════════════════
# SECCIÓN 5: SERVICIOS (ABSTRACTO + ESPECIALIZADOS)
# ══════════════════════════════════════════════════════════════════════

class EstadoServicio(Enum):
    DISPONIBLE = "disponible"
    OCUPADO    = "ocupado"
    MANTENIMIENTO = "mantenimiento"


class Servicio(EntidadBase, ABC):
    """
    Clase abstracta para todos los servicios de Software FJ.
    Define contrato común con métodos polimórficos.
    """

    IVA_DEFAULT = 0.19  # 19 % IVA Colombia

    def __init__(self, nombre: str, precio_base: float,
                 descripcion: str, capacidad_max: int = 1):
        super().__init__(nombre)
        self._precio_base: float = self._validar_precio(precio_base)
        self._descripcion: str = descripcion
        self._capacidad_max: int = max(1, int(capacidad_max))
        self._estado: EstadoServicio = EstadoServicio.DISPONIBLE

    def _validar_precio(self, precio: float) -> float:
        try:
            p = float(precio)
        except (TypeError, ValueError) as exc:
            raise ClienteInvalidoError("precio_base", precio) from exc
        if p <= 0:
            raise CalculoInconsistenteError(
                f"El precio base debe ser positivo, recibido: {precio}"
            )
        return p

    @property
    def precio_base(self) -> float:
        return self._precio_base

    @property
    def estado(self) -> EstadoServicio:
        return self._estado

    def cambiar_estado(self, nuevo: EstadoServicio) -> None:
        self._estado = nuevo

    def esta_disponible(self) -> bool:
        return self._estado == EstadoServicio.DISPONIBLE and self._activo

    # ── Métodos abstractos ─────────────────────────────────────────────
    @abstractmethod
    def calcular_costo(self, duracion_horas: float, **kwargs) -> float:
        """Calcula el costo total del servicio."""
        ...

    @abstractmethod
    def validar_parametros(self, **kwargs) -> None:
        """Valida parámetros específicos del servicio antes de reservar."""
        ...

    # ── Método sobrecargado (variantes con kwargs) ─────────────────────
    def calcular_costo_con_impuestos(
        self, duracion_horas: float,
        tasa_iva: Optional[float] = None,
        descuento: float = 0.0,
        **kwargs
    ) -> Dict[str, float]:
        """
        Variante sobrecargada que retorna desglose completo.
        Parámetros opcionales: tasa_iva, descuento.
        """
        iva = tasa_iva if tasa_iva is not None else self.IVA_DEFAULT
        if not (0.0 <= iva <= 1.0):
            raise CalculoInconsistenteError(f"IVA inválido: {iva}")
        if not (0.0 <= descuento <= 1.0):
            raise CalculoInconsistenteError(f"Descuento inválido: {descuento}")

        subtotal = self.calcular_costo(duracion_horas, **kwargs)
        monto_descuento = subtotal * descuento
        base_gravable = subtotal - monto_descuento
        monto_iva = base_gravable * iva
        total = base_gravable + monto_iva

        if total < 0:
            raise CalculoInconsistenteError(
                f"Total negativo calculado: {total}"
            )
        return {
            "subtotal": round(subtotal, 2),
            "descuento": round(monto_descuento, 2),
            "base_gravable": round(base_gravable, 2),
            "iva": round(monto_iva, 2),
            "total": round(total, 2),
        }

    def describir(self) -> str:
        return (f"{self.__class__.__name__} [{self._id}] '{self._nombre}'\n"
                f"  Precio base: ${self._precio_base:,.0f}/h | "
                f"Estado: {self._estado.value}\n"
                f"  {self._descripcion}")

    def validar(self) -> bool:
        return self._precio_base > 0 and self._activo


# ── Servicio 1: Reserva de Sala ────────────────────────────────────────
class ReservaSala(Servicio):
    """
    Servicio de alquiler de salas de reuniones/conferencias.
    Hereda de Servicio e implementa polimorfismo.
    """

    SALAS_DISPONIBLES = {
        "A1": {"capacidad": 10, "equipada": True},
        "B2": {"capacidad": 20, "equipada": True},
        "C3": {"capacidad": 5,  "equipada": False},
        "D4": {"capacidad": 50, "equipada": True},
    }

    def __init__(self, codigo_sala: str, precio_hora: float):
        if codigo_sala not in self.SALAS_DISPONIBLES:
            raise ServicioNoDisponibleError(
                codigo_sala,
                f"Sala desconocida. Opciones: {list(self.SALAS_DISPONIBLES)}"
            )
        info = self.SALAS_DISPONIBLES[codigo_sala]
        super().__init__(
            nombre=f"Sala {codigo_sala}",
            precio_base=precio_hora,
            descripcion=(f"Sala de reuniones {codigo_sala} — "
                         f"Capacidad: {info['capacidad']} personas | "
                         f"Equipada: {'Sí' if info['equipada'] else 'No'}"),
            capacidad_max=info["capacidad"],
        )
        self._codigo_sala = codigo_sala
        self._equipada: bool = info["equipada"]

    def calcular_costo(self, duracion_horas: float, **kwargs) -> float:
        asistentes: int = kwargs.get("asistentes", 1)
        extra_equipos: bool = kwargs.get("extra_equipos", False)
        costo = self._precio_base * duracion_horas
        if asistentes > self._capacidad_max // 2:          # > 50 % capacidad
            costo *= 1.15                                   # +15 % por alta ocupación
        if extra_equipos and not self._equipada:
            costo += 50_000                                 # Cargo por equipo adicional
        return costo

    def validar_parametros(self, **kwargs) -> None:
        duracion = kwargs.get("duracion_horas")
        asistentes = kwargs.get("asistentes", 1)
        if duracion is None:
            raise ParametroFaltanteError("duracion_horas")
        if duracion <= 0 or duracion > 12:
            raise ReservaInvalidaError(
                f"Duración inválida: {duracion}h (1–12 horas permitidas)"
            )
        if asistentes > self._capacidad_max:
            raise CapacidadExcedidaError(
                self._nombre, self._capacidad_max, asistentes
            )

    def describir(self) -> str:
        base = super().describir()
        return base + f"\n  Código sala: {self._codigo_sala} | Capacidad: {self._capacidad_max}"


# ── Servicio 2: Alquiler de Equipos ───────────────────────────────────
class AlquilerEquipo(Servicio):
    """Servicio de alquiler de equipos tecnológicos."""

    CATALOGO = {
        "laptop":       {"precio_dia": 80_000,  "stock": 5},
        "proyector":    {"precio_dia": 50_000,  "stock": 3},
        "tablet":       {"precio_dia": 40_000,  "stock": 8},
        "servidor":     {"precio_dia": 200_000, "stock": 2},
        "camara":       {"precio_dia": 60_000,  "stock": 4},
    }

    def __init__(self, tipo_equipo: str, cantidad: int = 1):
        tipo = tipo_equipo.lower()
        if tipo not in self.CATALOGO:
            raise ServicioNoDisponibleError(
                tipo, f"Equipo no en catálogo. Disponibles: {list(self.CATALOGO)}"
            )
        info = self.CATALOGO[tipo]
        if cantidad > info["stock"]:
            raise CapacidadExcedidaError(tipo, info["stock"], cantidad)
        super().__init__(
            nombre=f"Alquiler {tipo_equipo.capitalize()}",
            precio_base=info["precio_dia"],
            descripcion=f"Alquiler de {tipo_equipo} — Stock disponible: {info['stock']}",
            capacidad_max=info["stock"],
        )
        self._tipo = tipo
        self._cantidad = cantidad

    def calcular_costo(self, duracion_horas: float, **kwargs) -> float:
        # Se cobra por días completos (fracciones se redondean arriba)
        dias = math.ceil(duracion_horas / 8)
        cantidad: int = kwargs.get("cantidad", self._cantidad)
        costo = self._precio_base * dias * cantidad
        # Descuento por volumen
        if dias >= 5:
            costo *= 0.90   # 10 % descuento alquiler largo
        return costo

    def validar_parametros(self, **kwargs) -> None:
        duracion = kwargs.get("duracion_horas")
        cantidad = kwargs.get("cantidad", self._cantidad)
        if duracion is None:
            raise ParametroFaltanteError("duracion_horas")
        if duracion <= 0:
            raise ReservaInvalidaError("La duración debe ser positiva")
        stock = self.CATALOGO[self._tipo]["stock"]
        if cantidad > stock:
            raise CapacidadExcedidaError(self._tipo, stock, cantidad)

    def describir(self) -> str:
        base = super().describir()
        return base + f"\n  Tipo: {self._tipo} | Cantidad solicitada: {self._cantidad}"


# ── Servicio 3: Asesoría Especializada ────────────────────────────────
class AsesoriaTecnica(Servicio):
    """Servicio de asesorías técnicas especializadas."""

    ESPECIALIDADES = {
        "arquitectura_sw":  {"nivel": "senior", "tarifa": 150_000},
        "ciberseguridad":   {"nivel": "senior", "tarifa": 180_000},
        "inteligencia_ia":  {"nivel": "senior", "tarifa": 200_000},
        "devops":           {"nivel": "mid",    "tarifa": 120_000},
        "datos":            {"nivel": "senior", "tarifa": 160_000},
        "soporte_basico":   {"nivel": "junior", "tarifa": 60_000},
    }

    def __init__(self, especialidad: str, asesor_nombre: str):
        esp = especialidad.lower()
        if esp not in self.ESPECIALIDADES:
            raise ServicioNoDisponibleError(
                especialidad,
                f"Especialidad no disponible. Opciones: {list(self.ESPECIALIDADES)}"
            )
        info = self.ESPECIALIDADES[esp]
        super().__init__(
            nombre=f"Asesoría: {especialidad.replace('_', ' ').title()}",
            precio_base=info["tarifa"],
            descripcion=(f"Asesoría especializada en {especialidad} — "
                         f"Nivel {info['nivel']} | Asesor: {asesor_nombre}"),
        )
        self._especialidad = esp
        self._asesor = asesor_nombre
        self._nivel = info["nivel"]

    def calcular_costo(self, duracion_horas: float, **kwargs) -> float:
        remoto: bool = kwargs.get("remoto", False)
        sesiones: int = kwargs.get("sesiones", 1)
        costo = self._precio_base * duracion_horas * sesiones
        if remoto:
            costo *= 0.85   # 15 % descuento por modalidad remota
        # Recargo para asesorías urgentes (< 24h de anticipación)
        urgente: bool = kwargs.get("urgente", False)
        if urgente:
            costo *= 1.25
        return costo

    def validar_parametros(self, **kwargs) -> None:
        duracion = kwargs.get("duracion_horas")
        sesiones = kwargs.get("sesiones", 1)
        if duracion is None:
            raise ParametroFaltanteError("duracion_horas")
        if duracion < 0.5:
            raise ReservaInvalidaError("Duración mínima de asesoría: 30 min (0.5h)")
        if duracion > 8:
            raise ReservaInvalidaError("Duración máxima por sesión: 8 horas")
        if sesiones < 1:
            raise ReservaInvalidaError("Debe haber al menos 1 sesión")

    def describir(self) -> str:
        base = super().describir()
        return base + f"\n  Especialidad: {self._especialidad} | Asesor: {self._asesor}"


# ══════════════════════════════════════════════════════════════════════
# SECCIÓN 6: CLASE RESERVA
# ══════════════════════════════════════════════════════════════════════

class EstadoReserva(Enum):
    PENDIENTE   = "pendiente"
    CONFIRMADA  = "confirmada"
    CANCELADA   = "cancelada"
    COMPLETADA  = "completada"


class Reserva(EntidadBase):
    """
    Integra cliente + servicio + duración + estado.
    Maneja todo el ciclo de vida con excepciones robustas.
    """

    def __init__(self, cliente: Cliente, servicio: Servicio,
                 duracion_horas: float, **parametros):
        try:
            super().__init__(f"Reserva-{cliente.id}-{servicio.id}")
        except Exception as exc:
            raise ReservaInvalidaError(str(exc)) from exc

        # Validaciones previas
        if not isinstance(cliente, Cliente):
            raise ReservaInvalidaError("El cliente no es una instancia válida")
        if not isinstance(servicio, Servicio):
            raise ReservaInvalidaError("El servicio no es una instancia válida")
        if not cliente.validar():
            raise ReservaInvalidaError(f"Cliente {cliente.id} inactivo o inválido")
        if not servicio.esta_disponible():
            raise ServicioNoDisponibleError(
                servicio.nombre, f"Estado actual: {servicio.estado.value}"
            )

        # Validar parámetros del servicio
        servicio.validar_parametros(duracion_horas=duracion_horas, **parametros)

        self._cliente = cliente
        self._servicio = servicio
        self._duracion_horas = float(duracion_horas)
        self._parametros: Dict[str, Any] = parametros
        self._estado: EstadoReserva = EstadoReserva.PENDIENTE
        self._fecha_reserva = datetime.datetime.now()
        self._fecha_inicio: Optional[datetime.datetime] = None
        self._costo_calculado: Optional[float] = None
        self._desglose: Optional[Dict] = None
        self._motivo_cancelacion: Optional[str] = None

        # Vincula la reserva al cliente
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
    def costo_total(self) -> Optional[float]:
        return self._costo_calculado

    # ── Ciclo de vida ──────────────────────────────────────────────────
    def confirmar(self, fecha_inicio: Optional[datetime.datetime] = None) -> None:
        """Confirma la reserva y calcula el costo final."""
        try:
            if self._estado != EstadoReserva.PENDIENTE:
                raise OperacionNoPermitidaError(
                    "confirmar",
                    f"Estado actual es '{self._estado.value}', se requiere 'pendiente'"
                )
            # Calcular costo con desglose (sobrecarga del método)
            descuento = self._cliente.descuento_vip
            self._desglose = self._servicio.calcular_costo_con_impuestos(
                self._duracion_horas,
                descuento=descuento,
                **self._parametros
            )
            self._costo_calculado = self._desglose["total"]
            self._fecha_inicio = fecha_inicio or datetime.datetime.now()
            self._estado = EstadoReserva.CONFIRMADA
            self._servicio.cambiar_estado(EstadoServicio.OCUPADO)
            log.info(
                f"Reserva {self._id} CONFIRMADA | Cliente: {self._cliente.nombre} | "
                f"Servicio: {self._servicio.nombre} | Total: ${self._costo_calculado:,.0f}"
            )
        except (OperacionNoPermitidaError, CalculoInconsistenteError) as exc:
            log.error(f"Error al confirmar reserva {self._id}: {exc}")
            raise
        except Exception as exc:
            log.critico(f"Error inesperado confirmando reserva {self._id}: {exc}")
            raise ReservaInvalidaError(str(exc)) from exc

    def cancelar(self, motivo: str = "Sin motivo especificado") -> None:
        """Cancela la reserva si está en estado permitido."""
        try:
            if self._estado in (EstadoReserva.CANCELADA, EstadoReserva.COMPLETADA):
                raise OperacionNoPermitidaError(
                    "cancelar",
                    f"No se puede cancelar una reserva '{self._estado.value}'"
                )
            self._estado = EstadoReserva.CANCELADA
            self._motivo_cancelacion = motivo
            self._servicio.cambiar_estado(EstadoServicio.DISPONIBLE)
            self._cliente.quitar_reserva(self._id)
            log.warning(
                f"Reserva {self._id} CANCELADA | Motivo: {motivo}"
            )
        except OperacionNoPermitidaError:
            raise
        except Exception as exc:
            log.error(f"Error al cancelar reserva {self._id}: {exc}")
            raise ReservaInvalidaError(str(exc)) from exc

    def completar(self) -> None:
        """Marca la reserva como completada."""
        try:
            if self._estado != EstadoReserva.CONFIRMADA:
                raise OperacionNoPermitidaError(
                    "completar",
                    "Solo se pueden completar reservas confirmadas"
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
        costo_str = (f"${self._costo_calculado:,.0f}"
                     if self._costo_calculado else "Por calcular")
        desc = (f"Reserva [{self._id}] — {estado_str}\n"
                f"  Cliente:  {self._cliente.nombre} ({self._cliente.email})\n"
                f"  Servicio: {self._servicio.nombre}\n"
                f"  Duración: {self._duracion_horas}h | Costo total: {costo_str}")
        if self._desglose:
            desc += (f"\n  Desglose: Subtotal ${self._desglose['subtotal']:,.0f} | "
                     f"Descuento ${self._desglose['descuento']:,.0f} | "
                     f"IVA ${self._desglose['iva']:,.0f}")
        if self._motivo_cancelacion:
            desc += f"\n  Motivo cancelación: {self._motivo_cancelacion}"
        return desc

    def validar(self) -> bool:
        return (self._cliente.validar() and
                self._servicio.validar() and
                self._duracion_horas > 0)


# ══════════════════════════════════════════════════════════════════════
# SECCIÓN 7: GESTOR PRINCIPAL DEL SISTEMA
# ══════════════════════════════════════════════════════════════════════

class GestorSoftwareFJ:
    """
    Clase controladora principal.
    Administra colecciones de clientes, servicios y reservas.
    """

    def __init__(self):
        self._clientes: Dict[str, Cliente] = {}
        self._servicios: Dict[str, Servicio] = {}
        self._reservas: Dict[str, Reserva] = {}
        log.info("═══ Sistema Software FJ iniciado correctamente ═══")

    # ── Gestión de Clientes ────────────────────────────────────────────
    def registrar_cliente(self, nombre: str, email: str, telefono: str,
                          empresa: Optional[str] = None,
                          vip: bool = False) -> Cliente:
        try:
            cliente = Cliente(nombre, email, telefono, empresa, vip)
            self._clientes[cliente.id] = cliente
            log.info(f"Cliente registrado: {cliente.nombre} [{cliente.id}]")
            return cliente
        except (ClienteInvalidoError, ParametroFaltanteError) as exc:
            log.error(f"Fallo al registrar cliente '{nombre}': {exc}")
            raise
        except Exception as exc:
            log.critico(f"Error inesperado registrando cliente: {exc}")
            raise ClienteInvalidoError("general", str(exc)) from exc

    def obtener_cliente(self, cliente_id: str) -> Cliente:
        try:
            return self._clientes[cliente_id]
        except KeyError as exc:
            raise SoftwareFJError(
                f"Cliente '{cliente_id}' no encontrado", "ERR_NOT_FOUND"
            ) from exc

    # ── Gestión de Servicios ───────────────────────────────────────────
    def registrar_servicio(self, servicio: Servicio) -> Servicio:
        try:
            if not servicio.validar():
                raise ServicioNoDisponibleError(servicio.nombre, "Estado inválido")
            self._servicios[servicio.id] = servicio
            log.info(f"Servicio registrado: {servicio.nombre} [{servicio.id}]")
            return servicio
        except SoftwareFJError:
            raise
        except Exception as exc:
            log.error(f"Error registrando servicio: {exc}")
            raise ServicioNoDisponibleError("desconocido", str(exc)) from exc

    def obtener_servicio(self, servicio_id: str) -> Servicio:
        try:
            return self._servicios[servicio_id]
        except KeyError as exc:
            raise SoftwareFJError(
                f"Servicio '{servicio_id}' no encontrado", "ERR_NOT_FOUND"
            ) from exc

    # ── Gestión de Reservas ────────────────────────────────────────────
    def crear_reserva(self, cliente: Cliente, servicio: Servicio,
                      duracion_horas: float, **kwargs) -> Reserva:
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

    # ── Reportes ───────────────────────────────────────────────────────
    def reporte_resumen(self) -> str:
        total_confirmadas = sum(
            1 for r in self._reservas.values()
            if r.estado == EstadoReserva.CONFIRMADA
        )
        ingresos = sum(
            r.costo_total for r in self._reservas.values()
            if r.costo_total and r.estado in
               (EstadoReserva.CONFIRMADA, EstadoReserva.COMPLETADA)
        )
        return (
            f"\n{'═'*60}\n"
            f"  RESUMEN SOFTWARE FJ\n"
            f"{'═'*60}\n"
            f"  Clientes registrados : {len(self._clientes)}\n"
            f"  Servicios activos    : {len(self._servicios)}\n"
            f"  Total reservas       : {len(self._reservas)}\n"
            f"  Reservas confirmadas : {total_confirmadas}\n"
            f"  Ingresos estimados   : ${ingresos:,.0f} COP\n"
            f"{'═'*60}"
        )

    def listar_reservas(self) -> None:
        if not self._reservas:
            print("  (sin reservas registradas)")
            return
        for r in self._reservas.values():
            print(r.describir())
            print("-" * 50)


# ══════════════════════════════════════════════════════════════════════
# SECCIÓN 8: DEMOSTRACIÓN — 10+ OPERACIONES COMPLETAS
# ══════════════════════════════════════════════════════════════════════

def ejecutar_simulacion():
    """
    Simula 10+ operaciones completas con registros válidos e inválidos,
    servicios correctos e incorrectos, y reservas exitosas y fallidas.
    """
    gestor = GestorSoftwareFJ()
    SEPARADOR = "\n" + "─" * 60

    # ══ BLOQUE 1: Registro de Clientes ════════════════════════════════
    print(f"{SEPARADOR}\n  BLOQUE 1 — REGISTRO DE CLIENTES\n{SEPARADOR}")

    # OP-01: Cliente válido (VIP)
    try:
        c1 = gestor.registrar_cliente(
            "Andrés Torres", "andres.torres@empresa.co",
            "+57 300 123 4567", empresa="TechCorp SA", vip=True
        )
        print(f"✅ OP-01 | {c1.describir()}")
    except SoftwareFJError as exc:
        log.error(f"OP-01: {exc}")

    # OP-02: Cliente válido (regular)
    try:
        c2 = gestor.registrar_cliente(
            "María González", "maria.gonzalez@gmail.com", "3123456789"
        )
        print(f"\n✅ OP-02 | {c2.describir()}")
    except SoftwareFJError as exc:
        log.error(f"OP-02: {exc}")

    # OP-03: Cliente inválido — email mal formado
    print(f"\n🔴 OP-03 | Intento con email inválido:")
    try:
        gestor.registrar_cliente("Carlos Ruiz", "email-sin-arroba", "3001111111")
    except ClienteInvalidoError as exc:
        log.error(f"OP-03 capturado: {exc}")
        print(f"   Excepción capturada correctamente: {exc}")
    finally:
        print("   [finally] Bloque de limpieza ejecutado tras OP-03")

    # OP-04: Cliente inválido — nombre vacío
    print(f"\n🔴 OP-04 | Intento con nombre vacío:")
    try:
        gestor.registrar_cliente("", "ok@email.com", "3001234567")
    except ParametroFaltanteError as exc:
        log.error(f"OP-04 capturado: {exc}")
        print(f"   Excepción capturada: {exc}")
    else:
        print("   (sin error — inesperado)")

    # ══ BLOQUE 2: Creación de Servicios ═══════════════════════════════
    print(f"{SEPARADOR}\n  BLOQUE 2 — CREACIÓN DE SERVICIOS\n{SEPARADOR}")

    s1 = s2 = s3 = None

    # OP-05: Sala válida
    try:
        sala_b2 = ReservaSala("B2", precio_hora=120_000)
        gestor.registrar_servicio(sala_b2)
        s1 = sala_b2
        print(f"✅ OP-05 | {sala_b2.describir()}")
    except SoftwareFJError as exc:
        log.error(f"OP-05: {exc}")

    # OP-06: Equipo válido
    try:
        laptop = AlquilerEquipo("laptop", cantidad=2)
        gestor.registrar_servicio(laptop)
        s2 = laptop
        print(f"\n✅ OP-06 | {laptop.describir()}")
    except SoftwareFJError as exc:
        log.error(f"OP-06: {exc}")

    # OP-07: Asesoría válida
    try:
        asesoria = AsesoriaTecnica("ciberseguridad", "Laura Medina")
        gestor.registrar_servicio(asesoria)
        s3 = asesoria
        print(f"\n✅ OP-07 | {asesoria.describir()}")
    except SoftwareFJError as exc:
        log.error(f"OP-07: {exc}")

    # OP-08: Servicio inválido — sala inexistente
    print(f"\n🔴 OP-08 | Sala inexistente 'Z9':")
    try:
        sala_mala = ReservaSala("Z9", precio_hora=100_000)
        gestor.registrar_servicio(sala_mala)
    except ServicioNoDisponibleError as exc:
        log.error(f"OP-08 capturado: {exc}")
        print(f"   Excepción capturada: {exc}")
    finally:
        print("   [finally] Recursos de OP-08 liberados")

    # OP-09: Servicio inválido — precio negativo
    print(f"\n🔴 OP-09 | Precio base negativo:")
    try:
        equipo_malo = AlquilerEquipo("proyector")
        equipo_malo._precio_base = -1000    # Forzar estado inválido
        gestor.registrar_servicio(equipo_malo)
    except (CalculoInconsistenteError, ServicioNoDisponibleError) as exc:
        log.error(f"OP-09 capturado: {exc}")
        print(f"   Excepción capturada: {exc}")

    # ══ BLOQUE 3: Reservas ════════════════════════════════════════════
    print(f"{SEPARADOR}\n  BLOQUE 3 — RESERVAS\n{SEPARADOR}")

    if not (c1 and c2 and s1 and s2 and s3):
        print("  ⚠ Faltan entidades base para continuar simulación")
        return gestor

    # OP-10: Reserva exitosa — sala con cliente VIP
    r1 = None
    try:
        r1 = gestor.crear_reserva(c1, s1, duracion_horas=4, asistentes=8)
        r1.confirmar()
        print(f"✅ OP-10 | {r1.describir()}")
    except SoftwareFJError as exc:
        log.error(f"OP-10: {exc}")

    # OP-11: Reserva exitosa — asesoría remota urgente
    r2 = None
    try:
        r2 = gestor.crear_reserva(c2, s3, duracion_horas=2, remoto=True, urgente=True)
        r2.confirmar()
        print(f"\n✅ OP-11 | {r2.describir()}")
    except SoftwareFJError as exc:
        log.error(f"OP-11: {exc}")

    # OP-12: Reserva fallida — sala ya ocupada
    print(f"\n🔴 OP-12 | Sala ocupada (después de OP-10):")
    try:
        r_extra = gestor.crear_reserva(c2, s1, duracion_horas=2, asistentes=3)
        r_extra.confirmar()
    except ServicioNoDisponibleError as exc:
        log.error(f"OP-12 capturado: {exc}")
        print(f"   Excepción capturada: {exc}")

    # OP-13: Reserva fallida — asistentes exceden capacidad
    print(f"\n🔴 OP-13 | Exceso de asistentes:")
    sala_c3 = None
    try:
        sala_c3 = ReservaSala("C3", 80_000)
        gestor.registrar_servicio(sala_c3)
        r_cap = gestor.crear_reserva(c1, sala_c3, duracion_horas=2, asistentes=20)
    except CapacidadExcedidaError as exc:
        log.error(f"OP-13 capturado: {exc}")
        print(f"   Excepción capturada: {exc}")

    # OP-14: Reserva de equipo, luego cancelación
    r3 = None
    try:
        r3 = gestor.crear_reserva(c1, s2, duracion_horas=16, cantidad=2)
        r3.confirmar()
        print(f"\n✅ OP-14 | Reserva equipo confirmada:\n{r3.describir()}")
        r3.cancelar("Cliente cambió de planes")
        print(f"\n   Después de cancelar:\n{r3.describir()}")
    except SoftwareFJError as exc:
        log.error(f"OP-14: {exc}")

    # OP-15: Intento de doble cancelación (encadenamiento de excepciones)
    print(f"\n🔴 OP-15 | Doble cancelación:")
    if r3:
        try:
            r3.cancelar("Segundo intento")
        except OperacionNoPermitidaError as exc:
            log.error(f"OP-15 capturado: {exc}")
            print(f"   Excepción capturada: {exc}")
            # Encadenamiento: lanzar nueva excepción con contexto
            try:
                raise ReservaInvalidaError(
                    "Intento de cancelación sobre reserva ya cancelada"
                ) from exc
            except ReservaInvalidaError as exc2:
                print(f"   Excepción encadenada: {exc2}")
                print(f"   Causa original: {exc2.__cause__}")

    # OP-16: Completar reserva de asesoría
    if r2:
        try:
            r2.completar()
            print(f"\n✅ OP-16 | Asesoría completada:\n{r2.describir()}")
        except SoftwareFJError as exc:
            log.error(f"OP-16: {exc}")

    # ══ REPORTE FINAL ════════════════════════════════════════════════
    print(gestor.reporte_resumen())
    print(f"\n  LOG guardado en: software_fj_eventos.log\n")
    return gestor


# ══════════════════════════════════════════════════════════════════════
# PUNTO DE ENTRADA
# ══════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    print("╔══════════════════════════════════════════════════════════╗")
    print("║        SOFTWARE FJ — Sistema de Gestión Integral         ║")
    print("╚══════════════════════════════════════════════════════════╝")
    try:
        gestor = ejecutar_simulacion()
    except Exception as exc:
        log.critico(f"Error fatal no controlado: {exc}")
        raise
    