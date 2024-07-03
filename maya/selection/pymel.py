from typing import Any
import pymel.core as pm
from pymel.core.nodetypes import Transform
from pymel.core.general import MeshVertex, MeshEdge, MeshFace


def get_related_transform(item: Any) -> Transform:
    """
    Args:
        item:
    """
    if isinstance(item, Transform):
        return item
    elif isinstance(item, (MeshVertex, MeshEdge, MeshFace)):
        return item.node().getTransform()


def get_related_transforms(items: list) -> list:
    return list({get_related_transform(_) for _ in items})
