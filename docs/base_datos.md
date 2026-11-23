# Base de datos PostgreSQL

## Configuración

Las variables son `DATABASE_HOST`, `DATABASE_PORT`, `DATABASE_NAME`, `DATABASE_USER`, `DATABASE_PASSWORD` y `DATABASE_ECHO`. También se admite `DATABASE_URL` para automatización. `.env.example` no contiene secretos y `.env` está ignorado.

## Modelo

```text
devices
  id PK
  identifier VARCHAR(80) UNIQUE
  name VARCHAR(120)
  device_type {LUZ, VENTILADOR, ALARMA, PUERTA}
  current_state {ON, OFF, ACTIVE, INACTIVE, OPEN, CLOSED}
  created_at TIMESTAMPTZ
  updated_at TIMESTAMPTZ

execution_logs
  id PK
  device_identifier FK -> devices.identifier
  operation
  previous_state
  new_state
  executed_at TIMESTAMPTZ
```

## Migración e inicialización

Desde `backend/`:

```bash
../.venv/bin/alembic upgrade head
```

La migración `20261123_01` crea ambas tablas. Al iniciar FastAPI, `initialize_database()` crea únicamente tablas ausentes y agrega los cuatro dispositivos faltantes. No elimina ni sobrescribe registros. Alembic sigue siendo el mecanismo recomendado para evolucionar esquemas.

## Transacciones y pruebas

La API confirma una vez por programa. Estado y bitácora comparten transacción. Las pruebas requieren una base cuyo nombre termine en `_test`; el fixture se niega a recrear tablas si no cumple esta condición.

Para verificar persistencia, ejecute una orden, reinicie Uvicorn y consulte:

```bash
curl http://localhost:8000/api/devices/luz_sala
```

También puede inspeccionar sin modificar:

```bash
psql -d smarthome -c "SELECT identifier, current_state FROM devices ORDER BY id;"
psql -d smarthome -c "SELECT operation, previous_state, new_state FROM execution_logs ORDER BY id DESC LIMIT 10;"
```
