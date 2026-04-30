"""
servicio.py — Clase abstracta Servicio y sus tres implementaciones especializadas.
Software FJ — Sistema de Gestión Integral
"""

import math
from abc import abstractmethod
from enum import Enum
from typing import Dict, Optional

from entidad_base import EntidadBase
from excepciones import (
    CalculoInconsistenteError,
    CapacidadExcedidaError,
    ClienteInvalidoError,
    ParametroFaltanteError,
    ReservaInvalidaError,
    ServicioNoDisponibleError,
)


# ══════════════════════════════════════════════════════════════════════
# Estado del servicio
# ══════════════════════════════════════════════════════════════════════

class EstadoServicio(Enum):
    DISPONIBLE    = "disponible"
    OCUPADO       = "ocupado"
    MANTENIMIENTO = "mantenimiento"


# ══════════════════════════════════════════════════════════════════════
# Clase abstracta Servicio
# ══════════════════════════════════════════════════════════════════════

class Servicio(EntidadBase):
    """
    Clase abstracta para todos los servicios de Software FJ.
    Define el contrato común con métodos polimórficos y
    un método sobrecargado para calcular costos con desglose.
    """

    IVA_DEFAULT = 0.19  # 19 % (IVA Colombia)

    def __init__(
        self,
        nombre: str,
        precio_base: float,
        descripcion: str,
        capacidad_max: int = 1,
    ):
        super().__init__(nombre)
        self._precio_base: float = self._validar_precio(precio_base)
        self._descripcion: str = descripcion
        self._capacidad_max: int = max(1, int(capacidad_max))
        self._estado: EstadoServicio = EstadoServicio.DISPONIBLE

    # ── Validación interna ─────────────────────────────────────────────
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

    # ── Propiedades ────────────────────────────────────────────────────
    @property
    def precio_base(self) -> float:
        return self._precio_base

    @property
    def estado(self) -> EstadoServicio:
        return self._estado

    @property
    def capacidad_max(self) -> int:
        return self._capacidad_max

    # ── Control de estado ──────────────────────────────────────────────
    def cambiar_estado(self, nuevo: EstadoServicio) -> None:
        self._estado = nuevo

    def esta_disponible(self) -> bool:
        return self._estado == EstadoServicio.DISPONIBLE and self._activo

    # ── Métodos abstractos (polimorfismo) ──────────────────────────────
    @abstractmethod
    def calcular_costo(self, duracion_horas: float, **kwargs) -> float:
        """Calcula el costo base del servicio según sus reglas específicas."""
        ...

    @abstractmethod
    def validar_parametros(self, **kwargs) -> None:
        """Valida los parámetros propios del servicio antes de crear la reserva."""
        ...

    # ── Método sobrecargado con parámetros opcionales ──────────────────
    def calcular_costo_con_impuestos(
        self,
        duracion_horas: float,
        tasa_iva: Optional[float] = None,
        descuento: float = 0.0,
        **kwargs,
    ) -> Dict[str, float]:
        """
        Variante extendida de calcular_costo().
        Acepta tasa_iva y descuento opcionales y retorna un desglose completo.

        Parámetros:
            duracion_horas : duración del servicio en horas.
            tasa_iva       : fracción decimal (ej. 0.19). Default: IVA_DEFAULT.
            descuento      : fracción decimal de descuento (ej. 0.10 → 10 %).
            **kwargs       : parámetros adicionales pasados a calcular_costo().

        Retorna:
            dict con claves: subtotal, descuento, base_gravable, iva, total.
        """
        iva = tasa_iva if tasa_iva is not None else self.IVA_DEFAULT

        if not (0.0 <= iva <= 1.0):
            raise CalculoInconsistenteError(f"Tasa de IVA inválida: {iva}")
        if not (0.0 <= descuento <= 1.0):
            raise CalculoInconsistenteError(f"Descuento inválido: {descuento}")

        subtotal        = self.calcular_costo(duracion_horas, **kwargs)
        monto_descuento = subtotal * descuento
        base_gravable   = subtotal - monto_descuento
        monto_iva       = base_gravable * iva
        total           = base_gravable + monto_iva

        if total < 0:
            raise CalculoInconsistenteError(f"Total negativo calculado: {total}")

        return {
            "subtotal":      round(subtotal, 2),
            "descuento":     round(monto_descuento, 2),
            "base_gravable": round(base_gravable, 2),
            "iva":           round(monto_iva, 2),
            "total":         round(total, 2),
        }

    # ── Interfaz abstracta ─────────────────────────────────────────────
    def describir(self) -> str:
        return (
            f"{self.__class__.__name__} [{self._id}] '{self._nombre}'\n"
            f"  Precio base: ${self._precio_base:,.0f}/h | "
            f"Estado: {self._estado.value}\n"
            f"  {self._descripcion}"
        )

    def validar(self) -> bool:
        return self._precio_base > 0 and self._activo


# ══════════════════════════════════════════════════════════════════════
# Servicio 1: Reserva de Sala
# ══════════════════════════════════════════════════════════════════════

class ReservaSala(Servicio):
    """
    Servicio de alquiler de salas de reuniones y conferencias.
    Aplica recargo del 15 % cuando los asistentes superan el 50 % de capacidad.
    """

    SALAS_DISPONIBLES = {
        "A1": {"capacidad": 10, "equipada": True},
        "B2": {"capacidad": 20, "equipada": True},
        "C3": {"capacidad":  5, "equipada": False},
        "D4": {"capacidad": 50, "equipada": True},
    }

    def __init__(self, codigo_sala: str, precio_hora: float):
        if codigo_sala not in self.SALAS_DISPONIBLES:
            raise ServicioNoDisponibleError(
                codigo_sala,
                f"Sala desconocida. Opciones disponibles: {list(self.SALAS_DISPONIBLES)}"
            )
        info = self.SALAS_DISPONIBLES[codigo_sala]
        super().__init__(
            nombre=f"Sala {codigo_sala}",
            precio_base=precio_hora,
            descripcion=(
                f"Sala de reuniones {codigo_sala} — "
                f"Capacidad: {info['capacidad']} personas | "
                f"Equipada: {'Sí' if info['equipada'] else 'No'}"
            ),
            capacidad_max=info["capacidad"],
        )
        self._codigo_sala: str = codigo_sala
        self._equipada: bool   = info["equipada"]

    def calcular_costo(self, duracion_horas: float, **kwargs) -> float:
        asistentes: int   = kwargs.get("asistentes", 1)
        extra_equipos: bool = kwargs.get("extra_equipos", False)

        costo = self._precio_base * duracion_horas
        if asistentes > self._capacidad_max // 2:   # > 50 % de capacidad
            costo *= 1.15                            # +15 % por alta ocupación
        if extra_equipos and not self._equipada:
            costo += 50_000                          # Cargo por equipo adicional

        return costo

    def validar_parametros(self, **kwargs) -> None:
        duracion   = kwargs.get("duracion_horas")
        asistentes = kwargs.get("asistentes", 1)

        if duracion is None:
            raise ParametroFaltanteError("duracion_horas")
        if not (0 < duracion <= 12):
            raise ReservaInvalidaError(
                f"Duración inválida: {duracion}h (rango permitido: 0.5–12 horas)"
            )
        if asistentes > self._capacidad_max:
            raise CapacidadExcedidaError(self._nombre, self._capacidad_max, asistentes)

    def describir(self) -> str:
        return (
            super().describir()
            + f"\n  Código sala: {self._codigo_sala} | "
            f"Capacidad: {self._capacidad_max} personas"
        )


# ══════════════════════════════════════════════════════════════════════
# Servicio 2: Alquiler de Equipos
# ══════════════════════════════════════════════════════════════════════

class AlquilerEquipo(Servicio):
    """
    Servicio de alquiler de equipos tecnológicos.
    Cobra por días completos; aplica 10 % de descuento a partir de 5 días.
    """

    CATALOGO: Dict[str, Dict] = {
        "laptop":    {"precio_dia": 80_000,  "stock": 5},
        "proyector": {"precio_dia": 50_000,  "stock": 3},
        "tablet":    {"precio_dia": 40_000,  "stock": 8},
        "servidor":  {"precio_dia": 200_000, "stock": 2},
        "camara":    {"precio_dia": 60_000,  "stock": 4},
    }

    def __init__(self, tipo_equipo: str, cantidad: int = 1):
        tipo = tipo_equipo.lower()
        if tipo not in self.CATALOGO:
            raise ServicioNoDisponibleError(
                tipo_equipo,
                f"Equipo no encontrado en catálogo. Disponibles: {list(self.CATALOGO)}"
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
        self._tipo: str     = tipo
        self._cantidad: int = cantidad

    def calcular_costo(self, duracion_horas: float, **kwargs) -> float:
        dias     = math.ceil(duracion_horas / 8)              # Jornada de 8 h
        cantidad = kwargs.get("cantidad", self._cantidad)

        costo = self._precio_base * dias * cantidad
        if dias >= 5:
            costo *= 0.90   # 10 % de descuento por alquiler de largo plazo

        return costo

    def validar_parametros(self, **kwargs) -> None:
        duracion = kwargs.get("duracion_horas")
        cantidad = kwargs.get("cantidad", self._cantidad)

        if duracion is None:
            raise ParametroFaltanteError("duracion_horas")
        if duracion <= 0:
            raise ReservaInvalidaError("La duración debe ser mayor a cero")

        stock = self.CATALOGO[self._tipo]["stock"]
        if cantidad > stock:
            raise CapacidadExcedidaError(self._tipo, stock, cantidad)

    def describir(self) -> str:
        return (
            super().describir()
            + f"\n  Tipo: {self._tipo} | Cantidad solicitada: {self._cantidad}"
        )


# ══════════════════════════════════════════════════════════════════════
# Servicio 3: Asesoría Técnica Especializada
# ══════════════════════════════════════════════════════════════════════

class AsesoriaTecnica(Servicio):
    """
    Servicio de asesorías técnicas especializadas.
    Descuento 15 % en modalidad remota; recargo 25 % si es urgente (< 24 h).
    """

    ESPECIALIDADES: Dict[str, Dict] = {
        "arquitectura_sw": {"nivel": "senior", "tarifa": 150_000},
        "ciberseguridad":  {"nivel": "senior", "tarifa": 180_000},
        "inteligencia_ia": {"nivel": "senior", "tarifa": 200_000},
        "devops":          {"nivel": "mid",    "tarifa": 120_000},
        "datos":           {"nivel": "senior", "tarifa": 160_000},
        "soporte_basico":  {"nivel": "junior", "tarifa":  60_000},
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
            descripcion=(
                f"Asesoría especializada en {especialidad} — "
                f"Nivel {info['nivel']} | Asesor: {asesor_nombre}"
            ),
        )
        self._especialidad: str = esp
        self._asesor: str       = asesor_nombre
        self._nivel: str        = info["nivel"]

    def calcular_costo(self, duracion_horas: float, **kwargs) -> float:
        remoto:   bool = kwargs.get("remoto", False)
        sesiones: int  = kwargs.get("sesiones", 1)
        urgente:  bool = kwargs.get("urgente", False)

        costo = self._precio_base * duracion_horas * sesiones
        if remoto:
            costo *= 0.85   # -15 % por modalidad remota
        if urgente:
            costo *= 1.25   # +25 % por urgencia

        return costo

    def validar_parametros(self, **kwargs) -> None:
        duracion = kwargs.get("duracion_horas")
        sesiones = kwargs.get("sesiones", 1)

        if duracion is None:
            raise ParametroFaltanteError("duracion_horas")
        if duracion < 0.5:
            raise ReservaInvalidaError("Duración mínima de asesoría: 30 minutos (0.5 h)")
        if duracion > 8:
            raise ReservaInvalidaError("Duración máxima por sesión: 8 horas")
        if sesiones < 1:
            raise ReservaInvalidaError("Debe haber al menos 1 sesión")

    def describir(self) -> str:
        return (
            super().describir()
            + f"\n  Especialidad: {self._especialidad} | Asesor: {self._asesor}"
        )
