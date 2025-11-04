from typing import Any

from maya import cmds

from smks_core.src.maya.nodes.attributes.custom_attribute import (
    CustomAttribute)
from smks_core.src.maya.nodes.attributes.enums import MayaAttributeType
from smks_core.src.maya.nodes.xforms.enums import RotateOrder
from smks_core.src.smks_utils.maths import Vector2, Vector3


def filter_fake_list_value(value) -> tuple:
    """
    cmds.getAttr sometimes returns a list containing a single tuple.
    Make sure that the value returned is the tuple and not a list with a
    tuple in it.
    Args:
        value:

    Returns:

    """
    if isinstance(value, list) and len(value) == 1:
        if isinstance(value[0], tuple):
            return value[0]
    return value


def get_attribute_value(attribute: str):
    """
    Args:
        attribute:

    Returns:
        Filtered value
    """
    value = cmds.getAttr(attribute)
    return filter_fake_list_value(value)


def get_node_attribute_value(node,
                             attribute_name: str | CustomAttribute) -> Any:
    """

    Args:
        node: Maya node.
        attribute_name: Maya node attribute name

    Returns:
        Value returned by the attribute. Lists containing 1 tuple (such as
        double3 attributes) will return a filtered version containing only one
        tuple.
    """
    return get_attribute_value(f'{node}.{attribute_name}')


def get_typed_value(attribute: str):
    """

    Args:
        attribute:

    Returns:
        A Value wrapped in the appropriate NamedTuple of dataclass format
        from a Maya node attribute
        (e.g. Vector2(float, float) data instead of raw tuple(float, float)).
    """
    attribute_type = cmds.getAttr(attribute, typ=True)
    value = get_attribute_value(attribute)
    if attribute_type in (MayaAttributeType.SHORT2,
                          MayaAttributeType.LONG2,
                          MayaAttributeType.FLOAT2,
                          MayaAttributeType.DOUBLE2):
        return Vector2(*value)
    elif attribute_type in (MayaAttributeType.SHORT3,
                            MayaAttributeType.LONG3,
                            MayaAttributeType.FLOAT3,
                            MayaAttributeType.DOUBLE3):
        return Vector3(*value)
    return value


def get_attribute_name(node_attribute):
    return '.'.join(node_attribute.split('.')[1:])


def get_transform_rotate_order(transform: str):
    rotate_order_str = cmds.getAttr(f'{transform}.ro', asString=True)
    return RotateOrder(rotate_order_str)


def attr_exists(attr_name):
    if '.' not in attr_name:
        return False  # must include object and attribute, like "pCube1.translateX"

    obj, attr = attr_name.split('.', 1)
    return cmds.attributeQuery(attr, node=obj, exists=True)
