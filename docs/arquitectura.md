# Arquitectura

## Vista general

SmartHome separa la interfaz, la API y el front-end del compilador. Esta división permite incorporar semántica y ejecución sin duplicar el lenguaje en React.

```text
React/Vite
   │ POST /api/parse o /api/execute
   ▼
FastAPI ── validación HTTP (Pydantic)
   │
   ├── Lexer ── tokens o error léxico
   ├── Parser ── AST o error sintáctico
   ├── SymbolTable + SemanticAnalyzer ── errores semánticos
   ├── IRGenerator ── IR lineal
   ├── IRExecutor ── resultados secuenciales
   └── DeviceRepository ── SQLAlchemy ── PostgreSQL
```

## Componentes y responsabilidades

### Frontend

- `src/App.tsx`: estado de la pantalla y coordinación de la petición.
- `src/components/`: consola, tokens, AST, resultados y dispositivos persistentes.
- `src/services/compilerApi.ts`: única capa de comunicación REST; usa `VITE_API_URL`.
- `src/types/compiler.ts`: contrato TypeScript de la respuesta.

El frontend no simula cambios: utiliza únicamente estados confirmados por la API.

### API

- `app/main.py`: instancia FastAPI, CORS y composición de rutas.
- `app/api/routes.py`: endpoints de salud y análisis; convierte errores conocidos a HTTP 200 con `ok: false`.
- `app/schemas/commands.py`: solicitudes y respuestas Pydantic. Las solicitudes HTTP inválidas conservan los códigos de FastAPI (por ejemplo, 422).

### Compilador

- `tokens.py`: tipos, palabras reservadas, comandos y representación posicionada.
- `lexer.py`: escáner determinista escrito a mano.
- `parser.py`: parser descendente recursivo y construcción del AST.
- `ast_nodes.py`: nodos tipados y serialización explícita.
- `errors.py`: errores léxicos/sintácticos estructurados.
- `semantic.py` y `symbol_table.py`: resolución contra repositorio y compatibilidad.
- `ir.py` e `ir_generator.py`: contrato intermedio independiente de PostgreSQL.

### Persistencia y ejecución

- `database/`: URL desde entorno, engine, sesiones e inicialización idempotente.
- `models/`: tablas `devices` y `execution_logs`.
- `repositories/`: único punto con consultas SQLAlchemy.
- `execution/executor.py`: máquina IR; no realiza `commit` ni `rollback`.

## Flujo de procesamiento

1. React envía `{ "source": "..." }`.
2. Pydantic valida la forma HTTP.
3. Lexer y parser producen tokens y AST.
4. Para ejecutar, la tabla de símbolos resuelve dispositivos en PostgreSQL.
5. Se valida todo el programa; si hay errores no se genera ni ejecuta IR.
6. El generador traduce el AST validado a IR.
7. El ejecutor procesa IR secuencialmente dentro de la sesión actual.
8. FastAPI confirma una vez al terminar o revierte ante cualquier fallo.
9. React recibe resultados y la instantánea confirmada de dispositivos.

## Preparación para Sprint 3

El IR ya reserva el punto de extensión para `COMPARE`, `JUMP_IF_FALSE`, `NOTIFY` y `SEND_EMAIL`. Sensores pueden agregarse como símbolos respaldados por repositorios sin cambiar el lexer. Los efectos externos deberán ejecutarse mediante adaptadores y no formarán parte de transacciones SQL reversibles.
