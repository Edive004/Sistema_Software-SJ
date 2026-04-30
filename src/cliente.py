"""
cliente.py — Clase Cliente con encapsulación y validaciones robustas.
Software FJ — Sistema de Gestión Integral
"""

import re
from typing import Optional, List

from entidad_base import EntidadBase
from excepciones import ClienteInvalidoError, ParametroFaltanteError


class Cliente(EntidadBase):
    """
    Representa un cliente de Software FJ.
    Aplica encapsulación estricta: todos los atributos son privados
    y sólo se exponen mediante propiedades de solo lectura.
    Valida email y teléfono con expresiones regulares.
    """

    _PATTERN_EMAIL = re.compile(r"^[\w.\-+]+@[\w\-]+\.[a-zA-Z]{2,}$")
    _PATTERN_TEL   = re.compile(r"^\+?[\d\s\-()]{7,15}$")

    def __init__(
        self,
        nombre: str,
        email: str,
        telefono: str,
        empresa: Optional[str] = None,
        vip: bool = False,
    ):
        try:
            super().__init__(nombre)
            self._email: str = self._validar_email(email)
            self._telefono: str = self._validar_telefono(telefono)
            self._empresa: Optional[str] = empresa.strip() if empresa else None
            self._vip: bool = bool(vip)
            self._reservas_activas: List[str] = []  # IDs de reservas vigentes
            self._historial: List[str] = []          # Registro de eventos del cliente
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
        """Factor de descuento aplicable: 0.10 para clientes VIP, 0.0 para regulares."""
        return 0.10 if self._vip else 0.0

    @property
    def reservas_activas(self) -> List[str]:
        """Copia de la lista de IDs de reservas activas (inmutable desde fuera)."""
        return list(self._reservas_activas)

    # ── Gestión de reservas ────────────────────────────────────────────
    def agregar_reserva(self, reserva_id: str) -> None:
        """Vincula una reserva al cliente."""
        if reserva_id not in self._reservas_activas:
            self._reservas_activas.append(reserva_id)
            self._historial.append(f"Reserva {reserva_id} creada")

    def quitar_reserva(self, reserva_id: str) -> None:
        """Desvincula una reserva (cancelada o completada)."""
        if reserva_id in self._reservas_activas:
            self._reservas_activas.remove(reserva_id)
            self._historial.append(f"Reserva {reserva_id} finalizada")

    # ── Interfaz abstracta ─────────────────────────────────────────────
    def describir(self) -> str:
        tipo = "★ VIP" if self._vip else "Regular"
        emp  = f" | Empresa: {self._empresa}" if self._empresa else ""
        return (
            f"Cliente [{self._id}] {self._nombre} — {tipo}{emp}\n"
            f"  Email: {self._email} | Tel: {self._telefono}\n"
            f"  Reservas activas: {len(self._reservas_activas)}"
        )

    def validar(self) -> bool:
        return bool(self._nombre) and bool(self._email) and bool(self._telefono) and self._activo
