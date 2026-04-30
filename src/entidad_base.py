"""
entidad_base.py — Clase abstracta raíz del sistema.
Software FJ — Sistema de Gestión Integral
"""

import uuid
import datetime
from abc import ABC, abstractmethod

from excepciones import ParametroFaltanteError


class EntidadBase(ABC):
    """
    Clase abstracta raíz del sistema Software FJ.
    Define la interfaz y el estado común de todas las entidades.
    """

    def __init__(self, nombre: str):
        if not nombre or not isinstance(nombre, str):
            raise ParametroFaltanteError("nombre")
        self._id: str = str(uuid.uuid4())[:8].upper()
        self._nombre: str = nombre.strip()
        self._fecha_creacion: datetime.datetime = datetime.datetime.now()
        self._activo: bool = True

    # ── Propiedades de solo lectura ────────────────────────────────────
    @property
    def id(self) -> str:
        return self._id

    @property
    def nombre(self) -> str:
        return self._nombre

    @property
    def activo(self) -> bool:
        return self._activo

    @property
    def fecha_creacion(self) -> datetime.datetime:
        return self._fecha_creacion

    # ── Métodos abstractos (contrato obligatorio) ──────────────────────
    @abstractmethod
    def describir(self) -> str:
        """Retorna una descripción detallada de la entidad."""
        ...

    @abstractmethod
    def validar(self) -> bool:
        """Valida que la entidad esté en un estado consistente."""
        ...

    # ── Comportamiento común ───────────────────────────────────────────
    def desactivar(self) -> None:
        """Desactiva la entidad sin eliminarla."""
        self._activo = False

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(id={self._id}, nombre={self._nombre})"
