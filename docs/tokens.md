# Catálogo de tokens

Cada token contiene `type`, `value`, `line` y `column`. Las posiciones comienzan en 1 y señalan el primer carácter del lexema. `value` conserva exactamente el texto fuente; las cadenas conservan comillas y escapes en la lista de tokens.

| Tipo | Reconocimiento | Ejemplo |
|---|---|---|
| Comandos (`ENCENDER`…`CONSULTAR`) | Palabras reservadas de dispositivo, sin distinguir caja | `encender` |
| `LISTAR`, `DISPOSITIVOS` | Listado | `LISTAR` |
| `NOTIFICAR` | Notificación | `NOTIFICAR` |
| `ENVIAR`, `CORREO`, `A`, `MENSAJE` | Correo | `CORREO` |
| `SI`, `ENTONCES` | Condición | `SI` |
| `IDENTIFIER` | `[A-Za-z_][A-Za-z0-9_]*` no reservado | `Luz_Sala` |
| `NUMBER` | `[0-9]+(\.[0-9]+)?` | `30.5` |
| `STRING` | Texto entre comillas dobles | `"Hola"` |
| `COMPARATOR` | `==`, `!=`, `>`, `<`, `>=`, `<=` | `>=` |
| `NEWLINE` | `\n`, `\r` o `\r\n` | fin de línea |
| `EOF` | Fin de entrada | valor vacío |

## Prioridad y cadenas

Los comparadores de dos caracteres se intentan antes de los de uno. Un `\r\n` genera un único token. Las palabras con forma de identificador se comparan en mayúsculas con el catálogo reservado.

Se aceptan `\"`, `\\`, `\n`, `\r` y `\t`. El parser los decodifica explícitamente, sin `eval()` ni `exec()`. Otros escapes generan `INVALID_ESCAPE`; llegar a una nueva línea o al EOF antes de la comilla final genera `UNCLOSED_STRING`.

## Ejemplo de error

```json
{
  "category": "lexical",
  "code": "UNKNOWN_CHARACTER",
  "message": "carácter '@' no reconocido.",
  "line": 1,
  "column": 13
}
```

Los códigos léxicos actuales son `UNKNOWN_CHARACTER`, `UNCLOSED_STRING`, `INVALID_ESCAPE` e `INVALID_OPERATOR`.
