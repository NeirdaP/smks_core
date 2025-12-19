from typing import Any

from maya import cmds

from smks_core.src.maya.core.nodes.attributes.validator_utils import is_attribute
from smks_core.src.smks_utils.python import check_type


def get_set_attribute_kwargs_from_value_type(value) -> dict:
    """
    Determine the appropriate keyword arguments for setting an attribute
    based on the type of the provided value.

    Args:
        value: The value whose type is to be checked.

    Returns:
        A dictionary containing keyword arguments for setting the attribute.
        If the value is a string, the dictionary will include
        `{'type': 'string'}`.
        Otherwise, it will return an empty dictionary.
    """
    if isinstance(value, str):
        return {'type': 'string'}
    else:
        return {}

def set_attribute_value(node_attribute_name: str, value: Any):
    """
    Set the value of a node attribute with optional type-specific keyword
    arguments.

    Args:
        node_attribute_name (str): The name of the node attribute to set.
        value (Any): The value to set for the attribute. The type of the value
                     determines additional keyword arguments passed to
                     `cmds.setAttr`.

    Raises:
        ValueError: If `node_attribute_name` is invalid or fails validation.
    """
    if not is_attribute(node_attribute_name):
        raise ValueError('Expected a node_attribute_name containing a ".", '
                         f'got: {node_attribute_name}.')
    kwargs = get_set_attribute_kwargs_from_value_type(value)
    cmds.setAttr(node_attribute_name, value, **kwargs)


def set_joint_radius(maya_joint: str, radius_value):
    check_type(radius_value, float, 'radius_value')
    cmds.setAttr(f'{maya_joint}.radius', radius_value)


def set_attr_value_and_dv(attr_name: str, value: float):
    """
    Set both the attribute's value and its default value
    Args:
        attr_name:
        value:

    Returns:

    """
    cmds.setAttr(attr_name, value)
    cmds.addAttr(attr_name, e=True, dv=value)
