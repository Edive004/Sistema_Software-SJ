# Software FJ — Sistema de Gestión Integral


## Descripción

Aplicación desarrollada en Python que permite gestionar clientes, servicios y reservas, aplicando Programación Orientada a Objetos (POO) y un manejo robusto de excepciones.

El sistema simula un entorno real donde se controlan errores, estados y operaciones sin detener la ejecución.

---

## Funcionalidades

* Registro de clientes (VIP y regulares)
* Gestión de servicios:

  * Reserva de salas
  * Alquiler de equipos
  * Asesoría técnica
* Creación, confirmación, cancelación y finalización de reservas
* Manejo completo de excepciones personalizadas
* Registro de eventos y errores en archivo de logs

---

## Tecnologías utilizadas

* Python 3
* Programación Orientada a Objetos
* Manejo de excepciones
* Sistema de logging personalizado

---

## ▶Ejecución del proyecto

Ubicado en la carpeta raíz del proyecto:

```
python src/main.py
```

---

## Estructura del proyecto

```
src/
├── main.py
├── gestor.py
├── cliente.py
├── servicio.py
├── reserva.py
├── entidad_base.py
├── excepciones.py
└── logger.py
```

---

## Simulación del sistema

El programa ejecuta 16 operaciones que incluyen:

* Casos válidos
* Casos inválidos
* Manejo de errores
* Uso de:

  * try/except
  * try/except/else
  * try/finally
  * Encadenamiento de excepciones

El sistema continúa funcionando sin detenerse ante errores.

---

## Logs

Los eventos del sistema se almacenan en:

```
software_fj_eventos.log
```

---

## Autor

Edison Velasco
