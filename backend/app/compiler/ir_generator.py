"""Transform a semantically validated AST into linear IR."""

from typing import List

from app.domain.devices import COMMAND_STATES

from .ast_nodes import DeviceCommand, ListDevices, Program
from .ir import IRInstruction, IROperation


class IRGenerator:
    def generate(self, program: Program) -> List[IRInstruction]:
        instructions: List[IRInstruction] = []
        for statement in program.body:
            if isinstance(statement, DeviceCommand):
                if statement.command == "CONSULTAR":
                    instructions.append(
                        IRInstruction(IROperation.GET_STATE, statement.target, source_command=statement.command)
                    )
                else:
                    instructions.append(
                        IRInstruction(
                            IROperation.SET_STATE,
                            statement.target,
                            COMMAND_STATES[statement.command],
                            statement.command,
                        )
                    )
            elif isinstance(statement, ListDevices):
                instructions.append(
                    IRInstruction(IROperation.LIST_DEVICES, source_command="LISTAR DISPOSITIVOS")
                )
            else:
                raise ValueError("El AST contiene una instrucción no validada para ejecución.")
        instructions.append(IRInstruction(IROperation.HALT))
        return instructions
