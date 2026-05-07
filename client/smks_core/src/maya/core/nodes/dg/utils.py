from maya import cmds

# Local Imports
from .enums import MayaDgType


def dg_node(node_type: MayaDgType,
            name: str,
            parent: str | None=None) -> str:
    """
    Create and
    Args:
        node_type:
        name:
        parent: mandatory for arcLengthDimension nodes. Set to None otherwise.

    Returns:
        return a new Dependency Graph node
    """
    if not isinstance(node_type, MayaDgType):
        raise TypeError(f"Expected item_type of type (MayaDgType, RigDgType), "
                        f"got: {node_type=}")

    if node_type is MayaDgType.ARC_LENGTH_DIMENSION:
        assert cmds.objExists(parent), ("Please provide a parent for arc "
                                         "length dimension nodes.")
    else:
        parent = None

    new_node = cmds.createNode(node_type.value, name=name, parent=parent)
    return new_node