# Análisis semántico

El parser responde si una instrucción tiene forma válida; `SemanticAnalyzer` determina si puede ejecutarse en el dominio SmartHome. No modifica estados.

## Reglas

1. El identificador de todo `DeviceCommand` debe existir en el repositorio.
2. La operación debe pertenecer al conjunto permitido por el tipo del dispositivo.
3. `LISTAR DISPOSITIVOS` siempre es válido.
4. El programa completo se valida antes de generar IR.
5. `Conditional`, `Notify` y `SendEmail` producen `EXECUTION_NOT_IMPLEMENTED` al ejecutar en Sprint 2.

| Tipo | Operaciones |
|---|---|
| LUZ | ENCENDER, APAGAR, CONSULTAR |
| VENTILADOR | ENCENDER, APAGAR, CONSULTAR |
| ALARMA | ACTIVAR, DESACTIVAR, CONSULTAR |
| PUERTA | ABRIR, CERRAR, CONSULTAR |

## Errores

Los errores usan el mismo contrato del compilador: `category`, `code`, `message`, `line`, `column`.

- `UNKNOWN_DEVICE`: el identificador no existe.
- `OPERATION_NOT_ALLOWED`: operación incompatible con el tipo.
- `EXECUTION_NOT_IMPLEMENTED`: construcción reservada para Sprint 3.

Ejemplo:

```json
{
  "category": "semantic",
  "code": "OPERATION_NOT_ALLOWED",
  "message": "la operación ENCENDER no está permitida para dispositivos de tipo ALARMA.",
  "line": 1,
  "column": 1
}
```

`/api/parse` no aplica estas reglas para conservar su responsabilidad y contrato del Sprint 1.
