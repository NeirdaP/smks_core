from typing import Any

from maya import cmds

from pymonk.src.maya.limbs.models.attributes import MayaLimbAttribute
from smks_core.src.maya.core.maths_utils import filter_fake_list_value
from smks_core.src.maya.core.nodes.attributes.new_attribute_settings import (
    NewAttributeSettings)
from smks_core.src.maya.core.nodes.attributes.enums import MayaAttributeType
from smks_core.src.smks_utils.linguistics import SideName
from smks_core.src.smks_utils.maths import Vector2, Vector3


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
                             attribute_name: str | NewAttributeSettings) -> Any:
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
    if attribute == MayaLimbAttribute.SIDE:
        return SideName(value)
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


def attr_exists(attr_name):
    if '.' not in attr_name:
        return False  # must include object and attribute, like "pCube1.translateX"

    obj, attr = attr_name.split('.', 1)
    return cmds.attributeQuery(attr, node=obj, exists=True)
