SmartHome
Lenguaje de instrucciones para el control de dispositivos inteligentes simulados.

Proyecto integrador de Lenguajes y Autómatas II · Ingeniería en Sistemas Computacionales · Instituto Tecnológico de Oaxaca (TecNM).

SmartHome es una aplicación web que permite escribir, analizar y ejecutar programas en un lenguaje específico de dominio (DSL) en español. Integra un compilador propio desarrollado en Python, un intérprete de código intermedio, una interfaz React y servicios de persistencia y correo de pruebas.
Índice
- Características
- Arquitectura
- Tecnologías
- Instalación
- Uso del sistema
- Lenguaje SmartHome
- Compilador y optimización
- API REST
- Persistencia y correo
- Estructura del repositorio
- Pruebas
- Limitaciones y mejoras pendientes
- Equipo
Características
- Control y consulta de cuatro dispositivos virtuales.
- Consola de instrucciones en español, con análisis y ejecución independientes.
- Visualización de tokens, AST, IR original e IR optimizado.
- Detección de errores léxicos, sintácticos y semánticos.
- Condiciones evaluadas durante la ejecución del programa.
- Sensor de temperatura simulado con valor de 32 °C.
- Notificaciones internas persistentes y envío directo de correos mediante SMTP.
- Bitácora de cambios de estado en PostgreSQL.
- Despliegue de cuatro servicios mediante Docker Compose.
Arquitectura
```mermaid
flowchart TB
    U[Usuario] --> F[Frontend React / Nginx]
    F <-->|HTTP / JSON| A[API FastAPI]
    A --> L[Lexer y Parser]
    L --> T[AST]
    T -->|Analizar| R[Respuesta de análisis]
    T -->|Ejecutar| S[Análisis semántico]
    S --> I[Generador IR]
    I --> E[Ejecutor del IR original]
    I --> O[Optimizador IR]
    O --> V[IR optimizado para visualización]
    E -->|SQLAlchemy| P[(PostgreSQL)]
    E -->|SMTP después del commit| M[Mailpit]
    R --> F
    V --> F
    E -->|Resultados JSON| F
```
La interfaz se comunica con FastAPI mediante HTTP. El backend valida los programas y coordina el acceso a PostgreSQL y el envío de correo. Los cuatro servicios se ejecutan dentro de la infraestructura definida en [docker-compose.yml](docker-compose.yml).
Tecnologías
Capa	Tecnologías
Frontend	React 19.2, TypeScript 5.9, Vite 7.2, CSS
Calidad del frontend	ESLint 9
Construcción y servicio web	Node.js 20, npm, Nginx 1.27
Backend	Python 3.11 (Docker), FastAPI 0.115.12, Uvicorn 0.34.2
Acceso a datos	SQLAlchemy 2.0.44, Psycopg 3.2.12, Alembic 1.16.5
Persistencia	PostgreSQL 16
Pruebas	Pytest 8.3.5, HTTPX 0.28.1, FastAPI TestClient
Correo	SMTP y Mailpit
Infraestructura	Docker y Docker Compose


Instalación
Requisitos
- Git.
- Docker Desktop o Docker Engine con Docker Compose v2.
- Navegador web y conexión a Internet para construir las imágenes.
- Puertos 5173, 8000, 5432, 1025 y 8025 disponibles.
1. Clonar el repositorio
git clone https://github.com/cecDev-X/smartHome.git
cd smartHome
2. Iniciar los servicios
docker compose up --build -d
docker compose ps
En el arranque, el backend inicializa las tablas mediante SQLAlchemy create_all() e inserta los dispositivos iniciales faltantes. Las migraciones Alembic no se ejecutan automáticamente.
3. Acceder a la aplicación
Servicio	Dirección	Puerto interno
SmartHome	http://localhost:5173	80
API	http://localhost:8000	8000
Swagger UI	http://localhost:8000/docs	8000
Mailpit Web	http://localhost:8025	8025
PostgreSQL	localhost:5432	5432
SMTP	localhost:1025	1025


4. Verificar y detener
curl http://localhost:8000/api/health
docker compose logs -f backend
Para detener los servicios:
docker compose down
El volumen postgres_data conserva la información. Evita docker compose down -v si deseas mantenerla.
Configuración
El archivo .env.example contiene una referencia para la ejecución local. Docker Compose configura directamente las variables de los contenedores.
Variable	Valor de referencia en Docker	Función
DATABASE_HOST	postgres	Servidor de base de datos
DATABASE_PORT	5432	Puerto PostgreSQL
DATABASE_NAME	smarthome	Base de datos
DATABASE_USER	smarthome	Usuario de desarrollo
DATABASE_PASSWORD	Configurada en Compose	Contraseña de desarrollo
SMTP_HOST	mailpit	Servidor de correo
SMTP_PORT	1025	Puerto SMTP
SMTP_FROM	smarthome@localhost	Remitente
VITE_API_URL	http://localhost:8000	URL de la API para el navegador


Nota sobre Mailpit: el adaptador SMTP de la rama main habilita STARTTLS por defecto. Para el Mailpit local sin TLS, agrega SMTP_STARTTLS: "false" y SMTP_USE_SSL: "false" en services.backend.environment de docker-compose.yml y recrea el backend:
docker compose up -d --force-recreate backend
No utilices las credenciales de desarrollo ni publiques estos servicios directamente en Internet en un entorno de producción.
Uso del sistema
1. Abre la interfaz web.
2. Introduce una o varias instrucciones en la consola.
3. Selecciona Analizar para inspeccionar tokens y AST sin modificar datos.
4. Selecciona Ejecutar para validar y realizar las operaciones.
5. Consulta los estados de los dispositivos, resultados e instrucciones intermedias.
Programa de demostración
ENCENDER luz_sala
ACTIVAR alarma1
CONSULTAR alarma1
SI temperatura > 30 ENTONCES ENCENDER ventilador1
SI alarma1 == ACTIVADA ENTONCES NOTIFICAR "Alerta de seguridad"
ENVIAR CORREO A "casa@ejemplo.com" MENSAJE "Sistema de seguridad activado"
LISTAR DISPOSITIVOS
Con la temperatura simulada de 32 °C, el ventilador se enciende. La notificación queda almacenada y, con SMTP correctamente configurado, el correo aparece en Mailpit. El correo no se entrega a una cuenta externa mediante el servidor local de pruebas.
Lenguaje SmartHome
Dispositivos disponibles
Identificador	Tipo	Estado inicial	Operaciones
luz_sala	Luz	APAGADA	ENCENDER, APAGAR, CONSULTAR
ventilador1	Ventilador	APAGADO	ENCENDER, APAGAR, CONSULTAR
alarma1	Alarma	DESACTIVADA	ACTIVAR, DESACTIVAR, CONSULTAR
puerta_principal	Puerta	CERRADA	ABRIR, CERRAR, CONSULTAR


Comandos
Sintaxis	Función
ENCENDER identificador	Enciende una luz o ventilador
APAGAR identificador	Apaga una luz o ventilador
ACTIVAR identificador	Activa una alarma
DESACTIVAR identificador	Desactiva una alarma
ABRIR identificador	Abre una puerta
CERRAR identificador	Cierra una puerta
CONSULTAR identificador	Consulta el estado actual
LISTAR DISPOSITIVOS	Lista los dispositivos
NOTIFICAR "mensaje"	Registra una notificación
ENVIAR CORREO A "destinatario" MENSAJE "mensaje"	Solicita el envío de correo
SI identificador operador valor ENTONCES accion	Evalúa una condición y ejecuta su acción si es verdadera


Cada instrucción ocupa una línea. Se permiten líneas vacías; las palabras reservadas no distinguen mayúsculas de minúsculas, mientras que los identificadores conservan su capitalización. Las cadenas se delimitan mediante comillas dobles.

Los operadores numéricos son ==, !=, >, <, >= y <=. Las comparaciones de estados textuales admiten igualdad y desigualdad. En main, después de ENTONCES se admite un comando de dispositivo o NOTIFICAR, no otro condicional, listado ni envío de correo.
Ejemplos de errores
Entrada	Error esperado
ENCENDER luz_sala@	Léxico
ENCENDER	Sintáctico
ENCENDER dispositivo99	Semántico: dispositivo inexistente
ENCENDER alarma1	Semántico: operación incompatible
SI alarma1 > ACTIVADA ENTONCES ENCENDER luz_sala	Semántico: operador incompatible


Compilador y optimización
El procesamiento del lenguaje se implementa en backend/app/compiler/.
Etapa	Función
Lexer	Reconoce 22 categorías de tokens, incluidos 16 tipos de palabras reservadas.
Parser descendente	Verifica la sintaxis y genera el AST.
Análisis semántico	Comprueba identificadores, operaciones, tipos y comparadores.
Tabla de símbolos	Resuelve dispositivos mediante el repositorio.
Generador IR	Traduce el AST a operaciones intermedias.
Optimizador	Simplifica asignaciones consecutivas al mismo dispositivo.
IRExecutor	Interpreta secuencialmente las operaciones y los saltos.


Las operaciones IR son SET_STATE, GET_STATE, LIST_DEVICES, COMPARE, JUMP_IF_FALSE, NOTIFY, SEND_EMAIL y HALT.
Gramática EBNF resumida
Los símbolos en mayúsculas representan categorías de tokens.
programa = { NEWLINE }, instruccion,
           { NEWLINE, { NEWLINE }, instruccion }, { NEWLINE }, EOF ;
instruccion = comando_dispositivo | listado | notificacion | correo | condicional ;
comando_dispositivo = comando, IDENTIFIER ;
comando = ENCENDER | APAGAR | ACTIVAR | DESACTIVAR | ABRIR | CERRAR | CONSULTAR ;
listado = LISTAR, DISPOSITIVOS ;
notificacion = NOTIFICAR, STRING ;
correo = ENVIAR, CORREO, A, STRING, MENSAJE, STRING ;
condicional = SI, IDENTIFIER, COMPARATOR, valor, ENTONCES, accion ;
valor = NUMBER | STRING | IDENTIFIER ;
accion = comando_dispositivo | notificacion ;
Optimización de mirilla
Se aplican dos transformaciones: eliminación de asignaciones redundantes y eliminación de asignaciones sobrescritas.
IR original                  IR optimizado
SET_STATE luz_sala ON        SET_STATE luz_sala OFF
SET_STATE luz_sala OFF       HALT
HALT
Alcance actual: la API devuelve ambos IR, pero ejecuta el original. La reducción de asignaciones puede alterar la bitácora y los resultados intermedios; por ello no se afirma equivalencia completa del IR optimizado. Los destinos de salto también requieren revisión antes de ejecutar una versión reducida.
API REST
La documentación interactiva está disponible en /docs.
Método	Endpoint	Función
GET	/api/health	Estado del servicio
POST	/api/parse	Análisis léxico y sintáctico, sin efectos secundarios
POST	/api/execute	Validación, generación de IR y ejecución
GET	/api/devices	Lista de dispositivos
GET	/api/devices/{identifier}	Consulta individual
GET	/api/notifications	Notificaciones registradas
GET	/api/execution-logs	Bitácora de ejecución


Ejemplos mediante cURL
curl -X POST http://localhost:8000/api/parse \
  -H 'Content-Type: application/json' \
  -d '{"source":"ENCENDER luz_sala"}'

curl -X POST http://localhost:8000/api/execute \
  -H 'Content-Type: application/json' \
  -d '{"source":"ENCENDER luz_sala\nCONSULTAR luz_sala"}'

curl http://localhost:8000/api/notifications
La respuesta de ejecución incluye ok, tokens, ast, ir, optimized_ir, results, devices y errors.
Persistencia y correo
Tabla funcional	Contenido
devices	Identificadores, tipos y estados de dispositivos
execution_logs	Operaciones y estados anteriores y posteriores
notifications	Mensajes internos y fechas de creación


En la rama publicada, el ejecutor encola los correos en memoria y los envía después de confirmar la transacción SQL. SMTP es un efecto externo: si el envío falla después del commit, los cambios ya confirmados no se deshacen. Para probar correos, utiliza Mailpit en http://localhost:8025.
Estructura del repositorio
smartHome/
├── backend/
│   ├── app/
│   │   ├── api/             # Endpoints REST
│   │   ├── compiler/        # Lexer, Parser, AST, semántica e IR
│   │   ├── database/        # Sesiones y configuración
│   │   ├── domain/          # Reglas de dispositivos
│   │   ├── execution/       # Intérprete del IR
│   │   ├── models/          # Modelos SQLAlchemy
│   │   ├── repositories/    # Acceso a datos
│   │   ├── schemas/         # Contratos de la API
│   │   └── services/        # Adaptador SMTP
│   ├── migrations/          # Migraciones Alembic
│   ├── tests/               # Pruebas automatizadas
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/
│   ├── src/                 # Interfaz React
│   ├── Dockerfile
│   └── package.json
├── docs/                    # Documentación del proyecto
├── .env.example
└── docker-compose.yml
Pruebas
Backend
Con Docker Compose en ejecución, prepara una base separada de pruebas (solo la primera vez) y ejecuta Pytest dentro del contenedor:
docker compose exec postgres createdb -U smarthome -O smarthome smarthome_test
docker compose exec -e DATABASE_NAME=smarthome_test backend python -m pytest
Importante: las pruebas de persistencia crean y eliminan tablas. No ejecutes la suite sobre la base de datos principal. La configuración de pruebas exige un nombre terminado en _test.
Frontend
Desde la raíz del repositorio, con Node.js 20.19 o compatible:
cd frontend
npm ci
npm run lint
npm run build
Estos comandos verifican el análisis estático y la compilación del frontend; no constituyen una suite de pruebas de interfaz.

La auditoría local previa del equipo reportó 103 pruebas aprobadas en 0.54 segundos. Ese resultado corresponde a la versión auditada localmente y no certifica la rama publicada; ejecuta nuevamente la suite después de sincronizar los cambios.
Limitaciones y mejoras pendientes
- Integrar el IR optimizado con la ejecución sin perder efectos observables ni alterar destinos de salto.
- Incorporar persistencia del historial de entregas SMTP y sus estados, así como su endpoint de consulta.
- Admitir envío de correo como acción condicional.
- Mostrar notificaciones persistidas y lecturas de sensores en paneles específicos de la interfaz.
- Fortalecer la validación de mensajes vacíos y estados específicos de cada dispositivo.
- Automatizar las migraciones y añadir pruebas de interfaz e integración SMTP.
El sistema simula dispositivos; no controla hardware físico ni ejecuta reglas de automatización de forma permanente. Este repositorio está orientado a una demostración académica local.
Equipo
Equipo 8 · 7.º semestre · Grupo 7SC
- Avecillas Castillo Efren Marx
- Castellanos Rios Carlos Eduardo
- Serrano Cortes Jonathan
- Velasquez Montes Ignacio Luis
Institución: Instituto Tecnológico de Oaxaca — Tecnológico Nacional de México.

Asignatura: Lenguajes y Autómatas II.
SmartHome · Proyecto integrador académico.
