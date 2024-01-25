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


def duplicate_attribute(source_attribute, destination_item, prefix='',
                        kwargs_override=None):
    """
    Duplicate source attribute to destination item with same type, value and
    parameters
    :param source_attribute: source attribute
    :type source_attribute: pm.Attribute
    :param destination_item: destination item
    :type destination_item: pm.Transform
    :param prefix: can be used to any text before attribute's name
    :type prefix: str
    :param kwargs_override: optional dict to override certain keyword arguments.
    :type kwargs_override: dict
    :return: new duplicate attribute on destination item
    :rtype:
    """
    if kwargs_override is None:
        kwargs_override = dict()
    if not isinstance(prefix, string_types):
        raise TypeError('Expected a prefix of type {}, got {}'.format(
            string_types, type(prefix)))

    # Get info from source_attribute

    kwargs = get_attr_kwargs(source_attribute, prefix=prefix)
    source_attr_value = source_attribute.get()
    if source_attr_value is None and source_attribute.type() == 'string':
        source_attr_value = ''
    LOGGER.info(f'source_attr_value: {source_attr_value}')
    LOGGER.info(f'kwargs: {kwargs}')
    if kwargs_override:
        LOGGER.info(f'kwargs_override: {kwargs_override}')
        kwargs.update(kwargs_override)
        for hasLimit, limit in (('hasMinValue', 'minValue'),
                                ('hasMaxValue', 'maxValue')):
            if hasLimit in kwargs_override.keys():
                if kwargs_override.get(hasLimit) is False:
                    kwargs.pop(limit, None)
        LOGGER.info(f'kwargs: {kwargs}')

    # Create identical duplicated_attribute from kwargs and set it's value
    duplicated_attribute = add_kwarg_attribute(destination_item, **kwargs)
    if not kwargs_override:
        check_duplicate_attribute(source_attribute, duplicated_attribute)

    duplicated_attribute.set(source_attr_value)

    # set duplicated_Attribute's lock state according to source_attributes's
    if source_attribute.get(lock=True):
        duplicated_attribute.set(lock=True)

    attr_a = source_attribute
    attr_b = duplicated_attribute
    dv_a = pm.addAttr(attr_a, q=True, dv=True)
    dv_b = pm.addAttr(attr_b, q=True, dv=True)
    if dv_a and dv_b:
        LOGGER.info(f'Checking attr_a: {attr_a}')
        LOGGER.info(f'Checking attr_b: {attr_b}')
        assert dv_a == dv_b, (f'Expected same dv for attr_a {attr_a} and '
                              f'attr_b {attr_b}, got: {dv_a}, {dv_b}.')

    return duplicated_attribute
