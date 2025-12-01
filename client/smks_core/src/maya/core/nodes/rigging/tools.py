from maya import cmds

from smks_core.src.maya.core.nodes.exceptions import MayaNodeTypeError
from smks_core.src.maya.core.nodes.dag.shapes.enums import MayaShapeType
from smks_core.src.maya.core.nodes.rigging.constants import (
    RIG_DAG_TYPE_TO_STRUCTURE)
from smks_core.src.maya.core.nodes.dag.enums import RigDagType
from smks_core.src.maya.core.nodes.dg.enums import MayaDgType
from smks_core.src.maya.core.nodes.xforms.enums import MayaXform


def get_transform_type(rig_dag_type: RigDagType) -> MayaXform:
    return RIG_DAG_TYPE_TO_STRUCTURE[rig_dag_type].xform_type


def get_shape_type(rig_dag_type: RigDagType) -> MayaShapeType:
    return RIG_DAG_TYPE_TO_STRUCTURE[rig_dag_type].shape_type


def object_type(maya_node: str) -> MayaXform | MayaShapeType | MayaDgType:
    node_type = cmds.objectType(maya_node)
    for enum in [MayaXform, MayaShapeType, MayaDgType]:
        for _type in enum:
            if node_type == _type.value:
                return _type
    raise MayaNodeTypeError(f'Could not identify an Enum Type from node_type: '
                            f'{node_type}.')
