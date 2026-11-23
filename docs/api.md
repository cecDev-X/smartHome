# API REST

Base local: `http://localhost:8000/api`. Swagger: `/docs`.

## Salud y compilación

### `GET /api/health`

Conserva el contrato de Sprint 1.

### `POST /api/parse`

Recibe `{ "source": "..." }` y devuelve `ok`, `tokens`, `ast`, `errors`. No consulta PostgreSQL ni ejecuta.

## Dispositivos

### `GET /api/devices`

Devuelve todos los dispositivos. Cada elemento incluye:

```json
{
  "id": 1,
  "identifier": "luz_sala",
  "name": "Luz de sala",
  "device_type": "LUZ",
  "current_state": "OFF",
  "state_label": "APAGADA",
  "allowed_operations": ["APAGAR", "CONSULTAR", "ENCENDER"]
}
```

### `GET /api/devices/{identifier}`

Devuelve un dispositivo o HTTP 404. Si PostgreSQL no está disponible, devuelve HTTP 503 sin información sensible.

## Ejecución

### `POST /api/execute`

Solicitud:

```json
{ "source": "ENCENDER luz_sala\nCONSULTAR luz_sala" }
```

Respuesta abreviada:

```json
{
  "ok": true,
  "tokens": [],
  "ast": { "type": "Program", "body": [] },
  "ir": [
    { "operation": "SET_STATE", "target": "luz_sala", "value": "ON" },
    { "operation": "GET_STATE", "target": "luz_sala" },
    { "operation": "HALT" }
  ],
  "results": [
    {
      "command": "ENCENDER",
      "device": "luz_sala",
      "previous_state": "APAGADA",
      "new_state": "ENCENDIDA",
      "message": "Luz de sala cambió de APAGADA a ENCENDIDA correctamente."
    }
  ],
  "devices": [],
  "errors": []
}
```

Errores léxicos, sintácticos y semánticos controlados responden HTTP 200, `ok: false`, sin resultados. Para errores semánticos se conserva el AST, pero no se genera IR. Solicitudes JSON inválidas usan HTTP 422. Fallos de base de datos usan HTTP 503.
