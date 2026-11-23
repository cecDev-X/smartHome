# Motor de ejecución

`IRExecutor` interpreta instrucciones en orden. Recibe un `DeviceRepository` asociado a una sesión SQLAlchemy y deliberadamente no hace `commit` ni `rollback`: esa política pertenece al caso de uso HTTP.

## Política atómica

1. Lexer, parser y semántica procesan el programa completo.
2. Solo sin errores se genera IR.
3. Todos los opcodes usan la misma sesión/transacción.
4. Las consultas observan cambios anteriores gracias a `flush()`.
5. FastAPI hace un único `commit` al terminar.
6. Cualquier excepción provoca `rollback`, incluida la bitácora.

Cada `SET_STATE` crea un `execution_logs` con operación, estado anterior y nuevo. Una asignación idempotente, por ejemplo ENCENDER una luz encendida, es exitosa y registra ON→ON. `GET_STATE` y `LIST_DEVICES` no escriben bitácoras.

Los fallos semánticos usan HTTP 200 y `ok: false`. Los fallos de infraestructura PostgreSQL usan HTTP 503 con mensajes seguros. Los errores inesperados revierten y usan HTTP 500 sin exponer trazas.

Los correos/notificaciones no se simulan. Cuando existan, serán adaptadores externos y no se prometerá revertir efectos externos.
