from smks_core.logging import LOGGER, Indent
from six import string_types
from ..pymel_tools import get_pymel_attribute
from .duplicate import duplicate_attribute
from .connect import connect_attributes
from ..xforms import PM_TRANSFORM_TYPES


REPORT_ATTRIBUTE_IGNORE_TYPES = ('TdataCompound',)


def report_attribute(source_item, destination_item, attribute_name,
                     prefix='', force_locked=-1, indent=0):
    """
    Report attribute named attribute_name from source_item into
    destination_item
    :param source_item: item carrying an attribute named attribute_name
    :type source_item: pm.nt.Transform, pm.nt.Joint
    :param destination_item: item on which new attribute should be added
    :type destination_item: pm.nt.Transform, pm.nt.Joint
    :param attribute_name:
    :type attribute_name: str
    :param prefix:
    :type prefix: str
    :param force_locked:
    :type force_locked: int
    :param indent: logging indentation depth
    :type indent: int
    :return:
    :rtype:
    """

    if not isinstance(source_item, PM_TRANSFORM_TYPES):
        raise TypeError(f'Expected a source_item of type {PM_TRANSFORM_TYPES}, '
                        f'got {type(source_item)}')
    if not isinstance(destination_item, PM_TRANSFORM_TYPES):
        raise TypeError(f'Expected a destination_item of type '
                        f'{PM_TRANSFORM_TYPES}, got {type(destination_item)}')
    if not isinstance(attribute_name, string_types):
        raise TypeError(f'Expected an attribute_name of type {string_types}, '
                        f'got {type(attribute_name)}')

    ind = Indent(indent)
    LOGGER.debug(f'{ind.nt(1)}- {attribute_name}')

    source_attribute = get_pymel_attribute(source_item, attribute_name)

    if source_attribute.type() in REPORT_ATTRIBUTE_IGNORE_TYPES:
        LOGGER.warning(f'source_attr {source_attribute} will be ignored '
                       f'because it\'s type is in '
                       f'{REPORT_ATTRIBUTE_IGNORE_TYPES}.')
        pass

    duplicated_attribute = duplicate_attribute(source_attribute,
                                               destination_item, prefix=prefix)

    connect_attributes(source_attribute, duplicated_attribute, force=True,
                       lock=False)

    # Make new duplicated attribute appear on the channel box as keyable
    # and unlocked
    duplicated_attribute.set(lock=False, channelBox=True)
    duplicated_attribute.set(keyable=True)


def report_attributes(
        source_item,
        destination_item,
        attrs,
        prefix='',
        force_locked=-1,
        indent=0
):
    """
    Report Attribute.

    - duplicate attribute onto dest item
    - Copy it's value
    - re-connecting it from the new dest attribute
    :param source_item: source item
    :type source_item: transform
    :param attrs: list of attribute name
    :type attrs: list
    :param destination_item: destination item
    :type destination_item: transform
    :param prefix: prefix name to add before the duplicated attribute name
    :type prefix: str
    :param indent:
    :type indent:
    :param force_locked: specify the locked attribute behavior (-1 for
    ignore, 0 for raising errors when attributes are locked and 1 to force
    unlock and connection)
    :type force_locked: int
    """

    if not isinstance(source_item, PM_TRANSFORM_TYPES):
        raise TypeError('Expected a source_item of type {}, got {}'.format(
            PM_TRANSFORM_TYPES, type(source_item)))
    if not isinstance(destination_item, PM_TRANSFORM_TYPES):
        raise TypeError('Expected a destination_item of type {}, got {}'.format(
            PM_TRANSFORM_TYPES, type(destination_item)))
    if not isinstance(attrs, (list, tuple)):
        raise TypeError('Expected a list of attrs, got {}'.format(
            string_types, type(attrs)))

    ind = Indent(indent)

    # import logging
    # LOGGER.setLevel(logging.DEBUG)

    LOGGER.debug('{}attrs ({}): {}'.format(ind.nt(), attrs, len(attrs)))
    LOGGER.debug('{}source_item: {}'.format(ind.nt(), source_item))
    LOGGER.debug('{}destination_item: {}'.format(ind.nt(), destination_item))
    for attribute_name in attrs:
        report_attribute(
            source_item,
            destination_item,
            attribute_name,
            prefix=prefix,
            force_locked=force_locked,
            indent=1
        )
    # LOGGER.setLevel(logging.INFO)
