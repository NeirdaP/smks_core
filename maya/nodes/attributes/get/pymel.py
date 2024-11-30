import pymel.core as pm
from pymel.core import Attribute


def get_pymel_attribute_instance(node, attribute_name: str) -> Attribute:
    """

    Args:
        node: maya node
        attribute_name: attribute name

    Returns:
        Attribute instance.

    """
    return pm.PyNode(f'{node}.{attribute_name}')
