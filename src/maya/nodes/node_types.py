from typing import Union

from maya import cmds

from smks_core.src.maya.nodes.dag.shapes.enums import MayaShapeType
from smks_core.src.maya.nodes.dg.enums import MayaDgType
from smks_core.src.maya.nodes.xforms.enums import MayaXform


def get_maya_type(
        maya_node: str) -> Union[MayaXform, MayaShapeType, MayaDgType]:
    node_type = cmds.objectType(maya_node)
    for enum_type in (MayaXform, MayaShapeType, MayaDgType):
        try:
            return enum_type(node_type)
        except ValueError:
            pass
    raise TypeError(f'Unable to identify type from node: {maya_node}.')
