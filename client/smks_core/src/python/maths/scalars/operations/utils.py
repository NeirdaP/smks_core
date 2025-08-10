from smks_core.src.exceptions import NodeOperationError
from smks_core.src.python.maths.scalars.operations.enums import Operation


def get_has_min_value(operation: Operation) -> bool:
    if operation is Operation.ADD:
        return False
    elif operation is Operation.MULT:
        return True
    else:
        raise NodeOperationError(f'Expected {Operation} as an operator, got '
                                 f'{operation}')


def get_dv(operation: Operation, factor: float=None) -> float:
    """
    Return the default value associated with a neutral offset depending on
    the operation:
    - 1 for multiply operation (x * 1 = x)
    - 0 for addition operation (x + 0 = x)
    Args:
        operation: operation to be performed (ADD or MULT)
        factor: optional factor (MULT mode only).

    Returns:
        Either 0, if Operation is ADD, or 1 if Operation is MULT.
    """
    if operation is Operation.ADD:
        return 0
    elif operation is Operation.MULT:
        # factor = get_operation_value(operation)
        if factor:
            return 1 / factor
        return 1
    else:
        raise NodeOperationError(f'Expected {Operation} as an operator, got '
                                 f'{operation}')
