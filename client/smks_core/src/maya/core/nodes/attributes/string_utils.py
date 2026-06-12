from maya import cmds

from smks_core.src.maya.core.nodes.attributes import StringAttr
from smks_core.src.maya.core.nodes.attributes.utils import (
    add_model_attribute, attribute_exists)


def store_data_as_string_attr(maya_node: str, data: str,
                              custom_attribute: StringAttr):
    """
    Add a custom attribute and sets its value, assuming it's a string Attr
    Args:
        maya_node:
        data: string data to store as an attribute value
        custom_attribute: StringAttr instance
    """
    data_attr = f'{maya_node}.{custom_attribute}'

    if not attribute_exists(data_attr):
        data_attr = add_model_attribute(maya_node, custom_attribute)
    cmds.setAttr(data_attr, str(data), type='string')
