# Árbol de sintaxis abstracta (AST)

Los nodos son `dataclass` tipadas en `backend/app/compiler/ast_nodes.py` y exponen `to_dict()`. El JSON no conserva texto redundante ni posiciones; las posiciones permanecen en los tokens y errores. Los discriminadores `type` permiten extender el contrato.

## Nodos

| Nodo | Campos obligatorios | Uso |
|---|---|---|
| `Program` | `body: Statement[]` | Raíz del programa |
| `DeviceCommand` | `command`, `target` | Operación y dispositivo |
| `ListDevices` | — | Listado de dispositivos |
| `Notify` | `message` | Notificación simulada |
| `SendEmail` | `recipient`, `message` | Correo simulado |
| `Conditional` | `condition`, `consequent` | Condición y acción no anidada |
| `Comparison` | `left`, `operator`, `right` | Comparación estructurada |
| `Identifier` | `name` | Referencia con escritura original |
| `Literal` | `value`, `valueType` | Número o cadena decodificada |

`Statement` es la unión de los cinco tipos de instrucción. El consecuente condicional solo puede ser `DeviceCommand` o `Notify`. Los comandos se normalizan a mayúsculas, mientras los identificadores conservan su forma original.

## Ejemplo simple

```json
{
  "type": "Program",
  "body": [
    {
      "type": "DeviceCommand",
      "command": "ENCENDER",
      "target": "luz_sala"
    }
  ]
}
```

## Ejemplo condicional

Para `SI temperatura > 30 ENTONCES ENCENDER ventilador1`:

```json
{
  "type": "Program",
  "body": [
    {
      "type": "Conditional",
      "condition": {
        "type": "Comparison",
        "left": { "type": "Identifier", "name": "temperatura" },
        "operator": ">",
        "right": { "type": "Literal", "value": 30, "valueType": "number" }
      },
      "consequent": {
        "type": "DeviceCommand",
        "command": "ENCENDER",
        "target": "ventilador1"
      }
    }
  ]
}
```

No se serializan objetos Python arbitrarios. Todos los campos se transforman a diccionarios, listas y valores JSON primitivos de manera explícita.
