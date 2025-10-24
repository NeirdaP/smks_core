from pymel.core import Attribute
from pymel.core.nodetypes import Transform

from smks_core.src.maya.nodes.attributes.add import add_kwarg_attribute
from smks_core.src.maya.nodes.attributes.checks import (
    check_duplicate_attribute)
from smks_core.src.maya.nodes.attributes.get.pymel import get_attr_kwargs

from smks_core.src.smks_utils.python.object_types import check_type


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
