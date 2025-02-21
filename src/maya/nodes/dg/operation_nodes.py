from smks_core.src.maya.nodes.types.enums import MayaDgType
from smks_core.src.python.maths.enums import Operation


def get_node_type_from_operation(operation: Operation) -> MayaDgType:
    if operation is Operation.ADD:
        return MayaDgType.ADD_DOUBLE_LINEAR
    elif operation is operation.MULT:
        return MayaDgType.MULT_DOUBLE_LINEAR
    raise RuntimeError(f'Unexpected operation: {operation}.')
