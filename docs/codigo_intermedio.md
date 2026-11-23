# Código intermedio (IR)

El IR desacopla la sintaxis del motor y es lineal, tipado y serializable. `IRGenerator` solo recibe un AST semánticamente válido y no conoce SQLAlchemy.

## Instrucción

```json
{
  "operation": "SET_STATE",
  "target": "luz_sala",
  "value": "ON"
}
```

`target` y `value` se omiten cuando no corresponden. Internamente se conserva `source_command` para construir resultados y bitácoras, pero no es necesario para ejecutar el opcode.

## Operaciones Sprint 2

| IR | Origen | Efecto |
|---|---|---|
| `SET_STATE target value` | ENCENDER, APAGAR, ACTIVAR, DESACTIVAR, ABRIR, CERRAR | Asigna estado canónico |
| `GET_STATE target` | CONSULTAR | Lee el estado actual transaccional |
| `LIST_DEVICES` | LISTAR DISPOSITIVOS | Lee el catálogo |
| `HALT` | fin del programa | Detiene la máquina |

Traducciones de estado: ENCENDER→ON, APAGAR→OFF, ACTIVAR→ACTIVE, DESACTIVAR→INACTIVE, ABRIR→OPEN y CERRAR→CLOSED.

Ejemplo de secuencia:

```json
[
  { "operation": "SET_STATE", "target": "luz_sala", "value": "ON" },
  { "operation": "GET_STATE", "target": "luz_sala" },
  { "operation": "HALT" }
]
```

No hay optimizaciones. Sprint 3 podrá añadir `COMPARE`, `JUMP_IF_FALSE`, `NOTIFY` y `SEND_EMAIL` sin ejecutar nodos directamente desde el parser.
