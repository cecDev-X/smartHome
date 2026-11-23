# Backlog para GitHub Projects

No se crea ni publica un proyecto remoto sin autorización. Este listado está listo para copiarse manualmente a GitHub Projects. Responsable sugerido para Sprint 1: **Líder técnico**; las tareas futuras se asignan al integrante indicado por el equipo.

| Estado | Tarea | Responsable | Descripción | Criterio de aceptación |
|---|---|---|---|---|
| Terminado | Inicializar monorepo | Líder técnico | Estructura backend/frontend/docs, Git y exclusiones | Repositorio local inicializado; secretos, venv y `node_modules` ignorados |
| Terminado | Formalizar lenguaje | Líder técnico | EBNF, tokens y restricciones | Todos los comandos del Sprint 1 aparecen en gramática y documentación |
| Terminado | Implementar lexer | Líder técnico | Lexer propio con posiciones, cadenas y operadores | Produce tokens correctos y errores de carácter, cadena y escape |
| Terminado | Implementar AST | Líder técnico | Nodos tipados serializables | Todos los comandos producen JSON estructurado sin texto opaco |
| Terminado | Implementar parser | Líder técnico | Descenso recursivo y errores claros | Valida programas multilínea, líneas vacías y rechaza anidamiento |
| Terminado | Exponer API REST | Líder técnico | Health, parse, esquemas y CORS | `/api/parse` devuelve contrato estable y no cae con entrada inválida |
| Terminado | Construir consola React | Líder técnico | Editor, resultados, tokens, AST y errores | Consume FastAPI y funciona en escritorio/móvil |
| Terminado | Maquetar dispositivos provisionales | Líder técnico | Cuatro tarjetas con estado de muestra | Se aclara que los comandos no modifican estados |
| Terminado | Automatizar pruebas | Líder técnico | Lexer, parser y API | Casos obligatorios y adicionales pasan con Pytest |
| Terminado | Documentar Sprint 1 | Líder técnico | README, arquitectura, gramática, tokens, AST y cierre | Otro integrante puede instalar, ejecutar y extender el proyecto |
| Pendiente | Catálogo y tabla de símbolos | Integrante Sprint 2 | Modelar dispositivos y propiedades | Identificadores se resuelven y los desconocidos generan error semántico |
| Pendiente | Analizador semántico | Integrante Sprint 2 | Compatibilidad comando/dispositivo y tipos | `ENCENDER alarma1` deja de ser semánticamente válido sin cambiar el parser |
| Pendiente | Motor de ejecución simulado | Integrante Sprint 2 | Ejecutar AST validado sobre estado en memoria | Comandos válidos actualizan dispositivos de forma predecible |
| Pendiente | Estado frontend integrado | Integrante Sprint 2 | Reflejar resultados de ejecución | La UI actualiza tarjetas desde respuesta del backend, no localmente |
| Pendiente | Persistencia e historial | Integrante Sprint 3 | Repositorio de datos y auditoría | Estado e instrucciones sobreviven reinicios según requisitos futuros |

## Sprint 2

| Estado | Tarea | Responsable | Criterio de aceptación |
|---|---|---|---|
| Terminado | Tabla de símbolos | Líder técnico Sprint 2 | Resuelve catálogo y estado siempre desde repositorio |
| Terminado | Análisis semántico | Líder técnico Sprint 2 | Detecta inexistencia, incompatibilidad y pendientes con posición |
| Terminado | Generación IR | Líder técnico Sprint 2 | Traduce todos los comandos ejecutables y preserva orden |
| Terminado | PostgreSQL y migración | Líder técnico Sprint 2 | Esquema, seed idempotente y variables de entorno funcionales |
| Terminado | Ejecutor atómico | Líder técnico Sprint 2 | Commit único; consultas ven cambios y fallos revierten todo |
| Terminado | API de ejecución | Líder técnico Sprint 2 | Dispositivos y ejecución tienen contratos documentados |
| Terminado | Integración React | Líder técnico Sprint 2 | Estados proceden del backend y no hay actualizaciones optimistas falsas |
| Terminado | Pruebas Sprint 2 | Líder técnico Sprint 2 | Semántica, IR, PostgreSQL, rollback y regresión pasan |
| Pendiente | Condicionales e IR de control | Integrante Sprint 3 | COMPARE/JUMP_IF_FALSE ejecutan SI sin romper el IR actual |
| Pendiente | Adaptadores de comunicación | Integrante Sprint 3 | NOTIFY/SEND_EMAIL se implementan fuera de la transacción SQL |
| Pendiente | Historial visual | Integrante Sprint 3 | Consulta paginada y vista React de `execution_logs` |
