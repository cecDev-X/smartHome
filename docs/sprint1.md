# Informe del Sprint 1

## Objetivo

Entregar una aplicación web capaz de recibir programas SmartHome, analizarlos léxica y sintácticamente, construir un AST y presentar tokens o errores sin ejecutar acciones.

## Implementado

- Proyecto modular con backend y frontend independientes.
- Lenguaje formal documentado en EBNF.
- Lexer propio, insensible a caja para palabras reservadas y sensible a la escritura de identificadores.
- Posiciones de tokens y errores desde línea/columna 1.
- Cadenas con escapes controlados, números enteros/decimales y seis comparadores.
- Parser descendente recursivo para programas multilínea con líneas vacías.
- AST tipado para comandos, listado, notificación, correo y condicional.
- Errores léxicos y sintácticos estructurados.
- `GET /api/health` y `POST /api/parse`, CORS local y OpenAPI automático.
- React responsive con consola, estado, tabla de tokens, AST y dispositivos de muestra.
- Pruebas de lexer, parser y API, incluidos todos los casos obligatorios.

## Contrato de análisis

La respuesta siempre contiene:

```json
{
  "ok": true,
  "tokens": [],
  "ast": {},
  "errors": []
}
```

Los errores conocidos de compilación usan HTTP 200, `ok: false` y `ast: null`; una solicitud HTTP mal formada usa la validación normal de FastAPI.

## Verificaciones ejecutadas

Resultados obtenidos durante el cierre del sprint:

- `pytest -q`: **48 pruebas pasaron**.
- `npm run lint`: **sin errores ni advertencias**.
- `npm run build`: **build de producción completado**, 35 módulos transformados.
- Uvicorn real + `curl`: `GET /api/health` y un `POST /api/parse` multilínea respondieron correctamente.

Comandos reproducibles:

```bash
cd backend && ../.venv/bin/pytest
cd frontend && npm run lint
cd frontend && npm run build
```

El conjunto cubre comandos válidos, errores requeridos, operadores, posiciones, serialización, CORS y contrato HTTP.

## Limitaciones deliberadas

- No se ejecuta el AST ni se evalúan condiciones.
- No hay validación de existencia, tipo o compatibilidad de dispositivos.
- No existe tabla de símbolos funcional.
- Los correos y notificaciones no se envían.
- Los dispositivos del frontend son una vista estática provisional.
- No hay autenticación, persistencia, PostgreSQL, Docker ni historial.
- Se informa el primer error de compilación de cada solicitud; el contrato admite una lista para recuperación múltiple futura.

## Incidencias de preparación

La instalación inicial con el registro predeterminado de npm se bloqueó y dejó un `node_modules` parcial. Se apartó ese directorio generado y se realizó una instalación limpia mediante el espejo `https://registry.yarnpkg.com`; la instalación, el lint y el build terminaron correctamente. No fue necesario modificar el código por esta incidencia del entorno.

## Pendientes para Sprint 2

1. Definir catálogo de dispositivos y estado de simulación.
2. Implementar análisis semántico sobre el AST.
3. Separar diagnósticos semánticos de sintaxis.
4. Añadir motor de ejecución seguro y evaluación de condiciones.
5. Exponer contratos de ejecución sin romper `POST /api/parse`.
6. Conectar las tarjetas de React al estado suministrado por backend.
7. Añadir pruebas semánticas y de transición de estados.

Las tareas listas para GitHub Projects están en [`kanban.md`](kanban.md).
