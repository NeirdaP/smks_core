from six import string_types
import pymel.core as pm
from smks_core.logging import LOGGER
from .attr_kwargs import get_attr_kwargs
from .attr_kwargs import add_kwarg_attribute


def check_duplicate_attribute(source_attribute, duplicated_attribute):
    # Check src and new leader minValue
    src_min_value = pm.addAttr(source_attribute, q=True, minValue=True)
    min_value = pm.addAttr(duplicated_attribute, q=True, minValue=True)
    LOGGER.debug('source_attr.get(minValue=True): {}'.format(
        src_min_value))
    LOGGER.debug('new_leader_attr.get(minValue=True): {}'.format(
        min_value))
    if src_min_value != min_value:
        raise ValueError(
            'source_attr and new_leader_attr have different min_values ({}, {})'
            .format(src_min_value, min_value))

    source_attribute_type = source_attribute.type()
    duplicated_attribute_type = duplicated_attribute.type()

    if duplicated_attribute_type != source_attribute_type:
        raise TypeError(
            'Expected type {} for duplicated_attribute {}, got {}'.format(
                source_attribute_type, duplicated_attribute,
                duplicated_attribute_type))


def duplicate_attribute(source_attribute, destination_item, prefix=''):
    """
    Duplicate source attribute to destination item with same type, value and
    parameters
    :param source_attribute: source attribute
    :type source_attribute: pm.Attribute
    :param destination_item: destination item
    :type destination_item: pm.Transform
    :param prefix: can be used to any text before attribute's name
    :type prefix: str
    :return: new duplicate attribute on destination item
    :rtype:
    """
    if not isinstance(prefix, string_types):
        raise TypeError('Expected a prefix of type {}, got {}'.format(
            string_types, type(prefix)))

    # Get info from source_attribute
    kwargs = get_attr_kwargs(source_attribute, prefix=prefix)
    source_attr_value = source_attribute.get()
    if source_attr_value is None and source_attribute.type() == 'string':
        source_attr_value = ''
    LOGGER.debug('source_attr_value: {}'.format(source_attr_value))

    # Create identical duplicated_attribute from kwargs and set it's value
    duplicated_attribute = add_kwarg_attribute(destination_item, **kwargs)
    check_duplicate_attribute(source_attribute, duplicated_attribute)

    duplicated_attribute.set(source_attr_value)

    # set duplicated_Attribute's lock state according to source_attributes's
    if source_attribute.get(lock=True):
        duplicated_attribute.set(lock=True)

    return duplicated_attribute
