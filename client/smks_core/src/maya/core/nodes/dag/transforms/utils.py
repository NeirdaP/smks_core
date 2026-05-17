from maya import cmds
from maya.api import OpenMaya as om

from smks_core.src.maya.core.nodes.attributes.constants import RO_ATTR
from smks_core.src.maya.core.nodes.attributes.enums import RotateOrder


def reset_local_transform(node: str) -> None:
    sel = om.MSelectionList()
    sel.add(node)
    om.MFnTransform(sel.getDagPath(0)).setTransformation(om.MTransformationMatrix())


def set_transform_rotate_order(transform: str, rotate_order: RotateOrder):
    cmds.setAttr(f'{transform}.ro', rotate_order.value)


def get_transform_rotate_order(transform: str) -> RotateOrder:
    rotate_order_index = cmds.getAttr(f'{transform}.{RO_ATTR}')
    return RotateOrder(rotate_order_index)
