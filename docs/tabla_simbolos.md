# Tabla de símbolos

`SymbolTable` resuelve identificadores mediante una abstracción de repositorio. No almacena una copia mutable: cada resolución consulta `DeviceRepository`, por lo que PostgreSQL sigue siendo la única fuente de verdad.

## Símbolo de dispositivo

```text
identifier
name
device_type
current_state
operations
```

Catálogo inicial idempotente:

| Identificador | Nombre | Tipo | Estado canónico inicial | Estado visible |
|---|---|---|---|---|
| `luz_sala` | Luz de sala | LUZ | OFF | APAGADA |
| `ventilador1` | Ventilador | VENTILADOR | OFF | APAGADO |
| `alarma1` | Alarma | ALARMA | INACTIVE | DESACTIVADA |
| `puerta_principal` | Puerta principal | PUERTA | CLOSED | CERRADA |

La inicialización agrega únicamente identificadores faltantes: no elimina dispositivos ni restablece estados existentes.

Para Sprint 3, sensores podrán implementar la misma abstracción de resolución y exponer valores comparables sin mezclar su persistencia con el compilador.
