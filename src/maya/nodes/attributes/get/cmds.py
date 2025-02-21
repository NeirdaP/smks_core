from typing import Tuple, Union, Any

from maya import cmds

from smks_core.src.maya.nodes.attributes.custom_attribute import CustomAttribute


def filter_fake_list_value(value) -> Tuple:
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


def get_node_attribute_value(
        node, attribute_name: Union[str, CustomAttribute]) -> Any:
    """

    Args:
        node: Maya node.
        attribute_name: Maya node attribute name

    Returns:
        Value returned by the attribute. Lists containing 1 tuple (such as
        double3 attributes) will return a filtered version containing only one
        tuple.
    """
    value = cmds.getAttr(f'{node}.{attribute_name}')
    return filter_fake_list_value(value)
