"""FastAPI application entry point."""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.exc import SQLAlchemyError

from app.api.routes import router
from app.database.session import initialize_database

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(application: FastAPI):
    try:
        initialize_database()
        application.state.database_ready = True
    except SQLAlchemyError:
        application.state.database_ready = False
        logger.exception("PostgreSQL no está disponible; las rutas de compilación continúan activas.")
    yield

app = FastAPI(
    title="SmartHome Compiler API",
    description="Análisis léxico y sintáctico del lenguaje SmartHome.",
    version="2.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],
)

app.include_router(router)
