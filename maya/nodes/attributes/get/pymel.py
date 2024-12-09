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


def check_attrs_dv(attr_a: Attribute, attr_b: Attribute):
    """
    Check if both custom attributes have identical default values.
    Args:
        attr_a:
        attr_b:

    Raises:
        ValueError: if attr_a and attr_b do not have the same default value.

    """
    dv_a = pm.addAttr(attr_a, q=True, dv=True)
    dv_b = pm.addAttr(attr_b, q=True, dv=True)
    if not dv_a == dv_b:
        raise ValueError(f'Expected same dv for attr_a {attr_a} and attr_b '
                         f'{attr_b}, got: {dv_a}, {dv_b}.')
