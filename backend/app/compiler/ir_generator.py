"""Transform a semantically validated AST into linear IR."""

from typing import List

from app.domain.devices import COMMAND_STATES

from .ast_nodes import (
    Comparison,
    Conditional,
    DeviceCommand,
    Identifier,
    ListDevices,
    Literal,
    Notify,
    Program,
    SendEmail,
)
from .ir import IRInstruction, IROperation


class IRGenerator:
    def generate(self, program: Program) -> List[IRInstruction]:
        instructions: List[IRInstruction] = []
        for statement in program.body:
            if isinstance(statement, DeviceCommand):
                if statement.command == "CONSULTAR":
                    instructions.append(
                        IRInstruction(IROperation.GET_STATE, target=statement.target, source_command=statement.command)
                    )
                else:
                    instructions.append(
                        IRInstruction(
                            IROperation.SET_STATE,
                            target=statement.target,
                            value=COMMAND_STATES[statement.command],
                            source_command=statement.command,
                        )
                    )
            elif isinstance(statement, ListDevices):
                instructions.append(
                    IRInstruction(IROperation.LIST_DEVICES, source_command="LISTAR DISPOSITIVOS")
                )
            elif isinstance(statement, Notify):
                instructions.append(
                    IRInstruction(
                        IROperation.NOTIFY,
                        value=statement.message,
                        message=statement.message,
                        source_command="NOTIFICAR",
                    )
                )
            elif isinstance(statement, SendEmail):
                instructions.append(
                    IRInstruction(
                        IROperation.SEND_EMAIL,
                        target=statement.recipient,
                        value=statement.message,
                        recipient=statement.recipient,
                        message=statement.message,
                        source_command="ENVIAR CORREO",
                    )
                )
            elif isinstance(statement, Conditional):
                self._generate_conditional(statement, instructions)
            else:
                raise ValueError("El AST contiene una instrucci\u00f3n no validada para ejecuci\u00f3n.")
        instructions.append(IRInstruction(IROperation.HALT))
        return instructions

    def _generate_conditional(self, statement: Conditional, instructions: List[IRInstruction]) -> None:
        comparison = statement.condition
        right_value = self._comparison_value(comparison.right)
        instructions.append(
            IRInstruction(
                IROperation.COMPARE,
                target=comparison.left.name,
                value=right_value,
                left=comparison.left.name,
                operator=comparison.operator,
                right=right_value,
                source_command="SI",
            )
        )
        jump_index = len(instructions)
        instructions.append(IRInstruction(IROperation.JUMP_IF_FALSE, jump_to=None))
        consequent = statement.consequent
        if isinstance(consequent, DeviceCommand):
            if consequent.command == "CONSULTAR":
                instructions.append(
                    IRInstruction(IROperation.GET_STATE, target=consequent.target, source_command=consequent.command)
                )
            else:
                instructions.append(
                    IRInstruction(
                        IROperation.SET_STATE,
                        target=consequent.target,
                        value=COMMAND_STATES[consequent.command],
                        source_command=consequent.command,
                    )
                )
        elif isinstance(consequent, Notify):
            instructions.append(
                IRInstruction(
                    IROperation.NOTIFY,
                    value=consequent.message,
                    message=consequent.message,
                    source_command="NOTIFICAR",
                )
            )
        jump_target = len(instructions)
        instructions[jump_index] = IRInstruction(IROperation.JUMP_IF_FALSE, jump_to=jump_target)

    @staticmethod
    def _comparison_value(expression) -> object:
        if isinstance(expression, Literal):
            return expression.value
        if isinstance(expression, Identifier):
            return expression.name
        return None
