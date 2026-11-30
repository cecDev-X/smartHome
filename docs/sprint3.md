# Sprint 3 - SmartHome

## Funcionalidades desarrolladas

- Condicionales `SI ... ENTONCES ...` con `COMPARE` y `JUMP_IF_FALSE`.
- Validacion semantica de comparaciones y tipos.
- Sensor de temperatura simulado (`temperatura`).
- Optimizador de IR con dos reglas:
  1. Eliminacion de instrucciones redundantes consecutivas.
  2. Eliminacion de asignaciones sobrescritas.
- Notificaciones `NOTIFICAR` con `NOTIFY`, persistencia en PostgreSQL y consulta REST.
- Correo `ENVIAR CORREO` con `SEND_EMAIL` mediante SMTP/Mailpit.
- Visualizacion de IR original y optimizado en React.
- Historial de operaciones mediante `/api/execution-logs`.
- Docker Compose con frontend, backend, postgres y mailpit.

## Archivos creados o modificados

- `backend/app/compiler/ir.py`
- `backend/app/compiler/ir_generator.py`
- `backend/app/compiler/optimizer.py`
- `backend/app/compiler/semantic.py`
- `backend/app/execution/executor.py`
- `backend/app/services/email.py`
- `backend/app/models/notification.py`
- `backend/app/repositories/device_repository.py`
- `backend/app/api/routes.py`
- `backend/app/schemas/commands.py`
- `frontend/src/...`
- `docker-compose.yml`
- `backend/Dockerfile`
- `frontend/Dockerfile`
- `frontend/nginx.conf`
- `README.md`
- `docs/sprint3.md`

## Pruebas

- 89 pruebas automatizadas pasan.
- Condicionales verdaderos, falsos e incompatibles.
- Optimizaciones y conservacion de resultados.
- Notificaciones persistidas.
- Correos mediante Mailpit (verificacion manual en contenedor).

## Pendientes

- Verificacion completa de Docker Compose en entorno con daemon disponible.
- Envio de correo con estrategia post-commit mas avanzada (outbox) para garantizar atomicidad externa.