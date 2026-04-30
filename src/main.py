"""
main.py — Punto de entrada y simulación de 16 operaciones completas.
Software FJ — Sistema de Gestión Integral
"""

from gestor import GestorSoftwareFJ
from servicio import ReservaSala, AlquilerEquipo, AsesoriaTecnica
from excepciones import (
    CalculoInconsistenteError,
    CapacidadExcedidaError,
    ClienteInvalidoError,
    OperacionNoPermitidaError,
    ParametroFaltanteError,
    ReservaInvalidaError,
    ServicioNoDisponibleError,
    SoftwareFJError,
)
from logger import log

SEP = "\n" + "─" * 60


def ejecutar_simulacion():
    """
    Simula 16 operaciones completas que cubren:
      - Registros válidos e inválidos de clientes
      - Creación correcta e incorrecta de servicios
      - Reservas exitosas y fallidas
      - Confirmación, cancelación y completado de reservas
      - Uso de try/except, try/except/else, try/except/finally
      - Encadenamiento de excepciones (raise ... from ...)
    """
    gestor = GestorSoftwareFJ()

    # ══ BLOQUE 1: Registro de Clientes ════════════════════════════════
    print(f"{SEP}\n  BLOQUE 1 — REGISTRO DE CLIENTES\n{SEP}")

    # OP-01: Cliente VIP válido
    c1 = None
    try:
        c1 = gestor.registrar_cliente(
            "Andrés Torres", "andres.torres@empresa.co",
            "+57 300 123 4567", empresa="TechCorp SA", vip=True
        )
        print(f"✅ OP-01 | {c1.describir()}")
    except SoftwareFJError as exc:
        log.error(f"OP-01: {exc}")

    # OP-02: Cliente regular válido
    c2 = None
    try:
        c2 = gestor.registrar_cliente(
            "María González", "maria.gonzalez@gmail.com", "3123456789"
        )
        print(f"\n✅ OP-02 | {c2.describir()}")
    except SoftwareFJError as exc:
        log.error(f"OP-02: {exc}")

    # OP-03: Email inválido — try / except / finally
    print(f"\n🔴 OP-03 | Intento con email inválido:")
    try:
        gestor.registrar_cliente("Carlos Ruiz", "email-sin-arroba", "3001111111")
    except ClienteInvalidoError as exc:
        log.error(f"OP-03 capturado: {exc}")
        print(f"   Excepción capturada: {exc}")
    finally:
        print("   [finally] Bloque de limpieza ejecutado tras OP-03")

    # OP-04: Nombre vacío — try / except / else
    print(f"\n🔴 OP-04 | Intento con nombre vacío:")
    try:
        gestor.registrar_cliente("", "ok@email.com", "3001234567")
    except ParametroFaltanteError as exc:
        log.error(f"OP-04 capturado: {exc}")
        print(f"   Excepción capturada: {exc}")
    else:
        print("   (sin error — inesperado)")

    # ══ BLOQUE 2: Creación de Servicios ═══════════════════════════════
    print(f"{SEP}\n  BLOQUE 2 — CREACIÓN DE SERVICIOS\n{SEP}")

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

    # OP-08: Sala inexistente — try / except / finally
    print(f"\n🔴 OP-08 | Sala inexistente 'Z9':")
    try:
        sala_mala = ReservaSala("Z9", precio_hora=100_000)
        gestor.registrar_servicio(sala_mala)
    except ServicioNoDisponibleError as exc:
        log.error(f"OP-08 capturado: {exc}")
        print(f"   Excepción capturada: {exc}")
    finally:
        print("   [finally] Recursos de OP-08 liberados")

    # OP-09: Precio negativo forzado
    print(f"\n🔴 OP-09 | Precio base negativo:")
    try:
        equipo_malo = AlquilerEquipo("proyector")
        equipo_malo._precio_base = -1_000   # Forzar estado inválido
        gestor.registrar_servicio(equipo_malo)
    except (CalculoInconsistenteError, ServicioNoDisponibleError) as exc:
        log.error(f"OP-09 capturado: {exc}")
        print(f"   Excepción capturada: {exc}")

    # ══ BLOQUE 3: Reservas ════════════════════════════════════════════
    print(f"{SEP}\n  BLOQUE 3 — RESERVAS\n{SEP}")

    if not (c1 and c2 and s1 and s2 and s3):
        print("  ⚠ Faltan entidades base para continuar la simulación")
        return gestor

    # OP-10: Reserva exitosa — sala + cliente VIP
    r1 = None
    try:
        r1 = gestor.crear_reserva(c1, s1, duracion_horas=4, asistentes=8)
        r1.confirmar()
        print(f"✅ OP-10 | {r1.describir()}")
    except SoftwareFJError as exc:
        log.error(f"OP-10: {exc}")

    # OP-11: Asesoría remota y urgente
    r2 = None
    try:
        r2 = gestor.crear_reserva(c2, s3, duracion_horas=2, remoto=True, urgente=True)
        r2.confirmar()
        print(f"\n✅ OP-11 | {r2.describir()}")
    except SoftwareFJError as exc:
        log.error(f"OP-11: {exc}")

    # OP-12: Sala ya ocupada
    print(f"\n🔴 OP-12 | Sala ocupada (después de OP-10):")
    try:
        r_extra = gestor.crear_reserva(c2, s1, duracion_horas=2, asistentes=3)
        r_extra.confirmar()
    except ServicioNoDisponibleError as exc:
        log.error(f"OP-12 capturado: {exc}")
        print(f"   Excepción capturada: {exc}")

    # OP-13: Exceso de asistentes
    print(f"\n🔴 OP-13 | Asistentes superan la capacidad:")
    try:
        sala_c3 = ReservaSala("C3", 80_000)
        gestor.registrar_servicio(sala_c3)
        gestor.crear_reserva(c1, sala_c3, duracion_horas=2, asistentes=20)
    except CapacidadExcedidaError as exc:
        log.error(f"OP-13 capturado: {exc}")
        print(f"   Excepción capturada: {exc}")

    # OP-14: Reserva de equipo → confirmar → cancelar
    r3 = None
    try:
        r3 = gestor.crear_reserva(c1, s2, duracion_horas=16, cantidad=2)
        r3.confirmar()
        print(f"\n✅ OP-14 | Equipo confirmado:\n{r3.describir()}")
        r3.cancelar("Cliente cambió de planes")
        print(f"\n   Después de cancelar:\n{r3.describir()}")
    except SoftwareFJError as exc:
        log.error(f"OP-14: {exc}")

    # OP-15: Doble cancelación — encadenamiento de excepciones
    print(f"\n🔴 OP-15 | Doble cancelación:")
    if r3:
        try:
            r3.cancelar("Segundo intento")
        except OperacionNoPermitidaError as exc:
            log.error(f"OP-15 capturado: {exc}")
            print(f"   Excepción original: {exc}")
            try:
                raise ReservaInvalidaError(
                    "Intento de cancelación sobre reserva ya cancelada"
                ) from exc
            except ReservaInvalidaError as exc2:
                print(f"   Excepción encadenada: {exc2}")
                print(f"   Causa original: {exc2.__cause__}")

    # OP-16: Completar asesoría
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


if __name__ == "__main__":
    print("╔══════════════════════════════════════════════════════════╗")
    print("║        SOFTWARE FJ — Sistema de Gestión Integral         ║")
    print("╚══════════════════════════════════════════════════════════╝")
    try:
        ejecutar_simulacion()
    except Exception as exc:
        log.critico(f"Error fatal no controlado: {exc}")
        raise
