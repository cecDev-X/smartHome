# Informe del Sprint 2

## Objetivo

Extender el compilador del Sprint 1 con resolución semántica, IR, ejecución transaccional y estados persistentes visibles en React.

## Componentes implementados

- `SymbolTable` respaldada por repositorio, sin estado duplicado.
- `SemanticAnalyzer` con existencia, tipos, compatibilidad y funcionalidad pendiente.
- IR serializable con GET_STATE, SET_STATE, LIST_DEVICES y HALT.
- `IRExecutor` secuencial y neutral respecto de commit/rollback.
- Modelos SQLAlchemy para `devices` y `execution_logs`.
- Repositorio, seed idempotente, configuración por entorno y Alembic.
- Endpoints de dispositivos y ejecución.
- React con acciones Analizar/Ejecutar, resultados, IR y panel persistente.
- Carga y error de red sin cambios visuales optimistas falsos.

## Resultados verificados

- Suite backend: **88 pruebas aprobadas**.
- Regresión Sprint 1: las 48 pruebas originales permanecen aprobadas.
- ESLint: sin errores.
- TypeScript + Vite: build de producción correcto, 36 módulos transformados.
- PostgreSQL 16: migración, seed, transacciones, nueva sesión y reinicio de API verificados.

Demostración real ejecutada:

```text
ENCENDER => Luz de sala cambió de APAGADA a ENCENDIDA correctamente.
CONSULTAR => El estado actual de luz_sala es ENCENDIDA.
APAGAR => Luz de sala cambió de ENCENDIDA a APAGADA correctamente.
CONSULTAR => El estado actual de luz_sala es APAGADA.
```

IR observado: `SET_STATE`, `GET_STATE`, `SET_STATE`, `GET_STATE`, `HALT`. Tras reiniciar Uvicorn, `GET /api/devices/luz_sala` devolvió `current_state: OFF` y `state_label: APAGADA`, confirmando persistencia.

## Pruebas cubiertas

- Matriz semántica obligatoria y múltiples errores posicionados.
- Todas las traducciones AST→IR y preservación de orden.
- Luz, ventilador, alarma y puerta.
- Consulta dentro de la misma transacción y listado.
- Operación idempotente y bitácora.
- Persistencia desde una nueva sesión.
- Rechazo atómico por error semántico o de compilación.
- Rollback simulado después de la primera actualización.
- API, 404, contratos y funcionalidad de Sprint 3 rechazada.

## Problemas encontrados

- El repositorio inicial no tenía commits; la rama `feature/sprint-2` se creó sobre el estado no confirmado sin descartar archivos.
- PostgreSQL no estaba instalado; se instaló PostgreSQL 16 mediante Homebrew y se crearon bases nuevas exclusivas del proyecto.
- React 19 marcó una carga síncrona indirecta en `useEffect`; se sustituyó por una promesa cancelable y ESLint quedó limpio.

## Limitaciones y Sprint 3

- No se ejecutan condicionales, NOTIFICAR ni ENVIAR CORREO.
- No existen COMPARE/JUMP_IF_FALSE, optimizaciones ni REPETIR.
- No hay Docker Compose, autenticación ni historial visual.
- El historial sí se registra en PostgreSQL para una futura vista.
- Los sensores y sus valores aún no existen como símbolos persistentes.
