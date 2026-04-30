"""
logger.py — Módulo de registro de eventos y errores (Singleton).
Software FJ — Sistema de Gestión Integral
"""

import datetime


class Logger:
    """
    Singleton para registro de eventos y errores en archivo de logs.
    Garantiza una única instancia durante toda la ejecución.
    """

    _instance = None
    _log_file = "software_fj_eventos.log"

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def _escribir(self, nivel: str, mensaje: str) -> None:
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        linea = f"[{timestamp}] [{nivel:<7}] {mensaje}\n"
        try:
            with open(self._log_file, "a", encoding="utf-8") as f:
                f.write(linea)
        except OSError as e:
            print(f"[LOGGER-FALLBACK] No se pudo escribir en log: {e}")
        print(linea.strip())

    def info(self, msg: str) -> None:
        self._escribir("INFO", msg)

    def warning(self, msg: str) -> None:
        self._escribir("WARNING", msg)

    def error(self, msg: str) -> None:
        self._escribir("ERROR", msg)

    def critico(self, msg: str) -> None:
        self._escribir("CRITICO", msg)


# Instancia global — importar desde cualquier módulo con: from logger import log
log = Logger()
