"""Conservative peephole optimizer for SmartHome IR."""

from typing import List

from .ir import IRInstruction, IROperation


class IROptimizer:
    """Optimize IR while preserving observable behaviour where possible.

    The optimizer never reorders instructions and only removes adjacent
    state assignments that are provably redundant or overwritten.  It is
    intentionally conservative: queries, conditions, notifications, e-mails
    and control-flow instructions act as barriers.
    """

    def optimize(self, instructions: List[IRInstruction]) -> List[IRInstruction]:
        if not instructions:
            return list(instructions)

        # Keep HALT at the end; optimize the core separately.
        core = list(instructions)
        trailing_halt = None
        if core and core[-1].operation == IROperation.HALT:
            trailing_halt = core.pop()

        changed = True
        while changed:
            changed = False
            optimized: List[IRInstruction] = []
            index = 0
            while index < len(core):
                current = core[index]
                nxt = core[index + 1] if index + 1 < len(core) else None

                if (
                    nxt is not None
                    and current.operation == IROperation.SET_STATE
                    and nxt.operation == IROperation.SET_STATE
                    and current.target is not None
                    and current.target == nxt.target
                ):
                    # 1. Redundant consecutive assignment: remove the second.
                    if current.value == nxt.value:
                        optimized.append(current)
                        index += 2
                        changed = True
                        continue
                    # 2. Overwritten assignment: remove the first.
                    optimized.append(nxt)
                    index += 2
                    changed = True
                    continue

                optimized.append(current)
                index += 1
            core = optimized

        if trailing_halt is not None:
            core.append(trailing_halt)
        return core
