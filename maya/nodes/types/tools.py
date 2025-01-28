from typing import Union

from maya import cmds

from smks_core.logging import LOGGER
from smks_core.maya.exceptions import MayaNodeTypeError
from smks_core.maya.nodes.shapes.enums import MayaShapeType
from smks_core.maya.nodes.types.constants import RIG_DAG_TYPE_TO_STRUCTURE
from smks_core.maya.nodes.types.enums import RigDagType, MayaDgType
from smks_core.maya.nodes.xforms.enums import MayaXform


def get_transform_type(rig_dag_type: RigDagType) -> MayaXform:
    return RIG_DAG_TYPE_TO_STRUCTURE[rig_dag_type].xform_type


def get_shape_type(rig_dag_type: RigDagType) -> MayaShapeType:
    return RIG_DAG_TYPE_TO_STRUCTURE[rig_dag_type].shape_type


def object_type(maya_node: str) -> Union[MayaXform, MayaShapeType, MayaDgType]:
    node_type = cmds.objectType(maya_node)
    LOGGER.info(f'node_type: {node_type} (type: {type(node_type)})')
    for enum in [MayaXform, MayaShapeType, MayaDgType]:
        for _type in enum:
            if node_type == _type.value:
                LOGGER.info(f'Returning {_type} from {node_type}.')
                return _type
    raise MayaNodeTypeError(f'Could not identify an Enum Type from node_type: '
                            f'{node_type}.')
