from __future__ import annotations

from maya import cmds

from smks_core.src.maya.core.nodes.dag.shapes.enums import MayaShapeType
from smks_core.src.maya.core.nodes.dag.transforms.enums import MayaXform
from smks_core.src.maya.core.nodes.dg import MayaDgType
from smks_core.src.maya.core.nodes.enums import MayaNode
from smks_core.src.maya.core.nodes.exceptions import MayaNodeTypeError
from smks_core.src.maya.core.nodes.constants import RIG_DAG_TYPE_TO_STRUCTURE
from smks_core.src.maya.core.nodes.rigging_enums import RigDagType


def get_transform_type(rig_dag_type: RigDagType) -> MayaXform:
    return RIG_DAG_TYPE_TO_STRUCTURE[rig_dag_type].xform_type


def get_shape_type(rig_dag_type: RigDagType) -> MayaShapeType:
    return RIG_DAG_TYPE_TO_STRUCTURE[rig_dag_type].shape_type


def get_node_type(maya_node: str) -> MayaXform | MayaShapeType | MayaDgType:
    node_type = cmds.objectType(maya_node)
    for enum in [MayaXform, MayaShapeType, MayaDgType]:
        for _type in enum:
            if node_type == _type.value:
                return _type
    raise MayaNodeTypeError(f'Could not identify an Enum Type from node_type: '
                            f'{node_type}.')


def validate_maya_node_type(item_type: MayaNode | list[MayaNode])\
        -> str | list[str] | tuple[str]:
    """
    Convert given item_type into str. Use it before passing them to Maya.
    Args:
        item_type: MayaNode, list or tuple of MayaNodes

    Returns:
        str, list or tuple of str
    """
    if isinstance(item_type, (list, tuple)):
        valid_values = []
        for _ in item_type:
            if isinstance(_, MayaNode):
                valid_values.append(_.value)
            else:
                raise TypeError(f"Expected MayaNode, got: {_} of type: "
                                f"{type(_)}.")
        return valid_values
    elif isinstance(item_type, MayaNode):
        return item_type.value
    else:
        raise TypeError(f"Expected MayaNode, got: {item_type} of type: "
                        f"{type(item_type)}.")
