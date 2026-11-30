"""Pydantic contracts for compiler API endpoints."""

from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class ParseRequest(BaseModel):
    source: str = Field(..., description="Programa fuente escrito en el lenguaje SmartHome")


class TokenResponse(BaseModel):
    type: str
    value: str
    line: int
    column: int


class ErrorResponse(BaseModel):
    category: str
    code: str
    message: str
    line: int
    column: int


class ParseResponse(BaseModel):
    ok: bool
    tokens: List[TokenResponse]
    ast: Optional[Dict[str, Any]] = None
    errors: List[ErrorResponse]


class HealthResponse(BaseModel):
    status: str
    service: str
    version: str


class NotificationResponse(BaseModel):
    id: int
    message: str
    created_at: str


class ExecutionLogResponse(BaseModel):
    id: int
    device_identifier: str
    operation: str
    previous_state: str
    new_state: str
    executed_at: str


class DeviceResponse(BaseModel):
    id: int
    identifier: str
    name: str
    device_type: str
    current_state: str
    state_label: str
    allowed_operations: List[str]


class ExecutionResultResponse(BaseModel):
    command: str
    message: str
    device: Optional[str] = None
    previous_state: Optional[str] = None
    new_state: Optional[str] = None
    previous_state_code: Optional[str] = None
    new_state_code: Optional[str] = None
    devices: Optional[List[DeviceResponse]] = None


class ExecuteResponse(BaseModel):
    ok: bool
    tokens: List[TokenResponse]
    ast: Optional[Dict[str, Any]] = None
    ir: List[Dict[str, Any]]
    optimized_ir: List[Dict[str, Any]] = []
    results: List[ExecutionResultResponse]
    devices: List[DeviceResponse]
    errors: List[ErrorResponse]
