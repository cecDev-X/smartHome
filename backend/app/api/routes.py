"""REST endpoints exposed by the SmartHome backend."""

from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.compiler.ir_generator import IRGenerator
from app.compiler.errors import CompilerError
from app.compiler.lexer import Lexer
from app.compiler.parser import Parser
from app.compiler.semantic import SemanticAnalyzer
from app.compiler.symbol_table import SymbolTable
from app.database.session import get_db
from app.execution.executor import IRExecutor, serialize_device
from app.repositories.device_repository import DeviceRepository
from app.schemas.commands import (
    DeviceResponse,
    ExecuteResponse,
    HealthResponse,
    ParseRequest,
    ParseResponse,
)

router = APIRouter(prefix="/api")


@router.get("/health", response_model=HealthResponse)
def health() -> HealthResponse:
    # Preserve the Sprint 1 response contract; the OpenAPI application version is 2.0.0.
    return HealthResponse(status="ok", service="smarthome-backend", version="1.0.0")


@router.post("/parse", response_model=ParseResponse)
def parse_source(request: ParseRequest) -> ParseResponse:
    lexer = Lexer(request.source)
    try:
        tokens = lexer.tokenize()
        ast = Parser(tokens).parse()
        return ParseResponse(
            ok=True,
            tokens=[token.to_dict() for token in tokens],
            ast=ast.to_dict(),
            errors=[],
        )
    except CompilerError as error:
        return ParseResponse(
            ok=False,
            tokens=[token.to_dict() for token in lexer.tokens],
            ast=None,
            errors=[error.to_dict()],
        )


@router.get("/devices", response_model=List[DeviceResponse])
def list_devices(db: Session = Depends(get_db)):
    try:
        return [serialize_device(device) for device in DeviceRepository(db).list_all()]
    except SQLAlchemyError as error:
        raise HTTPException(status_code=503, detail="La base de datos no está disponible.") from error


@router.get("/devices/{identifier}", response_model=DeviceResponse)
def get_device(identifier: str, db: Session = Depends(get_db)):
    try:
        device = DeviceRepository(db).get_by_identifier(identifier)
    except SQLAlchemyError as error:
        raise HTTPException(status_code=503, detail="La base de datos no está disponible.") from error
    if device is None:
        raise HTTPException(status_code=404, detail=f"El dispositivo '{identifier}' no existe.")
    return serialize_device(device)


@router.post("/execute", response_model=ExecuteResponse)
def execute_source(request: ParseRequest, db: Session = Depends(get_db)):
    lexer = Lexer(request.source)
    try:
        tokens = lexer.tokenize()
        ast = Parser(tokens).parse()
    except CompilerError as error:
        return ExecuteResponse(
            ok=False,
            tokens=[token.to_dict() for token in lexer.tokens],
            ast=None,
            ir=[],
            results=[],
            devices=[],
            errors=[error.to_dict()],
        )

    repository = DeviceRepository(db)
    try:
        semantic_errors = SemanticAnalyzer(SymbolTable(repository)).analyze(ast)
        if semantic_errors:
            db.rollback()
            return ExecuteResponse(
                ok=False,
                tokens=[token.to_dict() for token in tokens],
                ast=ast.to_dict(),
                ir=[],
                results=[],
                devices=[serialize_device(device) for device in repository.list_all()],
                errors=[error.to_dict() for error in semantic_errors],
            )

        instructions = IRGenerator().generate(ast)
        results = IRExecutor(repository).execute(instructions)
        db.commit()
        devices = [serialize_device(device) for device in repository.list_all()]
        return ExecuteResponse(
            ok=True,
            tokens=[token.to_dict() for token in tokens],
            ast=ast.to_dict(),
            ir=[instruction.to_dict() for instruction in instructions],
            results=[result.to_dict() for result in results],
            devices=devices,
            errors=[],
        )
    except SQLAlchemyError as error:
        db.rollback()
        raise HTTPException(
            status_code=503,
            detail="No fue posible completar la transacción de base de datos.",
        ) from error
    except Exception as error:
        db.rollback()
        raise HTTPException(status_code=500, detail="La ejecución no pudo completarse de forma segura.") from error
