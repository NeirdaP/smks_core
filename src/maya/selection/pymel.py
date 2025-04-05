from typing import Any, List

from pymel import core as pm
from pymel.core.nodetypes import Transform
from pymel.core.general import (MeshVertex, MeshEdge, MeshFace, PyNode)

from smks_core.src.maya.nodes.dg.enums import MayaDgType


def get_related_transform(item: Any) -> Transform:
    """
    Args:
        item:
    Returns:
        item if it is a transform node, or the transform related to
        item (assuming it is a component).
    """
    if isinstance(item, pm.nt.Transform):
        return item
    elif isinstance(item, (MeshVertex, MeshEdge, MeshFace)):
        return item.node().getTransform()


def get_related_transforms(items: List[Any]) -> List[Transform]:
    return list({get_related_transform(_) for _ in items})


def get_maya_nodes(node_type: MayaDgType=None) -> List[PyNode]:
    if node_type in MayaDgType:
        node_types = [node_type.value]
    elif isinstance(node_type, (tuple, list)):
        node_types = [_.value for _ in node_type]
    else:
        raise TypeError(f'Expected node_type of type (MayaNodeType, list, '
                        f'tuple), got: {node_type} of type: {type(node_type)}')
    return pm.ls(type=node_types, sl=True)


