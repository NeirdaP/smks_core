import pymel.core as pm
from pymel.core import Attribute
from pymel.core.nodetypes import Transform

from smks_core.logging import LOGGER

from smks_core.python.object_types import check_type

from smks_core.maya.nodes.attributes.attr_kwargs import (get_attr_kwargs,
                                                         add_kwarg_attribute)


def check_duplicate_attribute(source_attribute, duplicated_attribute):
    # Check src and new leader minValue
    src_min_value = pm.addAttr(source_attribute, q=True, minValue=True)
    min_value = pm.addAttr(duplicated_attribute, q=True, minValue=True)
    LOGGER.debug(f'source_attr.get(minValue=True): {src_min_value}')
    LOGGER.debug(f'new_leader_attr.get(minValue=True): {min_value}')
    if src_min_value != min_value:
        raise ValueError(f'source_attr and new_leader_attr have different '
                         f'min_values ({src_min_value}, {min_value})')

    source_attribute_type = source_attribute.type()
    duplicated_attribute_type = duplicated_attribute.type()

    if duplicated_attribute_type != source_attribute_type:
        raise TypeError(f'Expected type {source_attribute_type} for '
                        f'duplicated_attribute {duplicated_attribute}, got '
                        f'{duplicated_attribute_type}.')


def check_dvs_are_identical(attr_a: Attribute, attr_b: Attribute):
    """
    Check that both user defined attributes have the same default value.
    Args:
        attr_a:
        attr_b:

    Raises:
        ValueError: if attr_a and attr_b do not have the same default value.
    """
    dv_a = pm.addAttr(attr_a, q=True, dv=True)
    dv_b = pm.addAttr(attr_b, q=True, dv=True)
    if dv_a and dv_b and not dv_a == dv_b:
        raise ValueError(f'Expected same dv for attr_a {attr_a} and attr_b '
                         f'{attr_b}, got: {dv_a}, {dv_b}.')


def duplicate_attribute(source_attribute: Attribute,
                        destination_item: Transform,
                        prefix: str=None,
                        kwargs_override: dict=None):
    """
    Duplicate source attribute to destination item with same type, value and
    parameters
    Args:
        source_attribute: source attribute
        destination_item: destination item
        prefix: can be used to any text before attribute's name
        kwargs_override: optional dict to override certain keyword arguments.

    Returns:
        New duplicate attribute on destination item
    """
    if prefix is None:
        prefix = ''

    if kwargs_override is None:
        kwargs_override = dict()
    check_type(prefix, str, 'prefix')

    # Get info from source_attribute

    kwargs = get_attr_kwargs(source_attribute, prefix=prefix)
    source_attr_value = source_attribute.get()
    if source_attr_value is None and source_attribute.type() == 'string':
        source_attr_value = ''
    if kwargs_override:
        kwargs.update(kwargs_override)
        for hasLimit, limit in (('hasMinValue', 'minValue'),
                                ('hasMaxValue', 'maxValue')):
            if hasLimit in kwargs_override.keys():
                if kwargs_override.get(hasLimit) is False:
                    kwargs.pop(limit, None)

    # Create identical duplicated_attribute from kwargs and set its value
    duplicated_attribute = add_kwarg_attribute(destination_item, **kwargs)
    if not kwargs_override:
        check_duplicate_attribute(source_attribute, duplicated_attribute)

    duplicated_attribute.set(source_attr_value)

    # set duplicated_Attribute's lock state according to source_attributes's
    if source_attribute.get(lock=True):
        duplicated_attribute.set(lock=True)

    # Disabled because not always relevant.
    # check_dvs_are_identical(source_attribute, duplicated_attribute)

    return duplicated_attribute
