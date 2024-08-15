from smks_core.logging import LOGGER, Indent

from smks_core.maya.pymel.virtual_instances.get import get_pymel_attribute
from .duplicate import duplicate_attribute
from .connect import connect_attributes


REPORT_ATTRIBUTE_IGNORE_TYPES = ('TdataCompound',)


def report_attribute(new_leader_item, original_attribute_holder_item,
                     attribute_name,
                     prefix='', force_locked=-1, indent=0):
    """
    Report attribute named attribute_name from source_item onto
    destination_item
    :param new_leader_item: on which new attribute should be added.
    :type new_leader_item: pm.nt.Transform, pm.nt.Joint
    :param original_attribute_holder_item: item that already holds the
    original attribute.
    :type original_attribute_holder_item: pm.nt.Transform, pm.nt.Joint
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
    if not isinstance(attribute_name, str):
        raise TypeError(f'Expected an attribute_name of type {str}, '
                        f'got {type(attribute_name)}')

    ind = Indent(indent)
    LOGGER.debug(f'{ind.nt(1)}- {attribute_name}')

    original_attribute = get_pymel_attribute(original_attribute_holder_item,
                                             attribute_name)

    if original_attribute.type() in REPORT_ATTRIBUTE_IGNORE_TYPES:
        LOGGER.warning(f'source_attr {original_attribute} will be ignored '
                       f'because it\'s type is in '
                       f'{REPORT_ATTRIBUTE_IGNORE_TYPES}.')
        pass

    duplicated_attribute = duplicate_attribute(original_attribute,
                                               new_leader_item,
                                               prefix=prefix)

    connect_attributes(duplicated_attribute, original_attribute, force=True,
                       lock=False)

    # Make new duplicated attribute appear on the channel box as keyable
    # and unlocked
    duplicated_attribute.set(lock=False, channelBox=True)
    duplicated_attribute.set(keyable=True)
    return duplicated_attribute


def report_attributes(source_item, destination_item, attrs, prefix='',
                      force_locked=-1):
    """
    Report Attribute.
    - duplicate attribute onto dest item
    - Copy its value
    - re-connecting it from the new dest attribute
    :param source_item: source item
    :type source_item: transform
    :param attrs: list of attribute name
    :type attrs: list
    :param destination_item: destination item
    :type destination_item: transform
    :param prefix: prefix name to add before the duplicated attribute name
    :type prefix: str
    :param force_locked: specify the locked attribute behavior (-1 for
    ignore, 0 for raising errors when attributes are locked and 1 to force
    unlock and connection)
    :type force_locked: int
    """
    assert isinstance(attrs, (list, tuple)), (f'Expected a list of attrs, '
                                              f'got {attrs}')
    reported_attrs = []
    for attribute_name in attrs:
        reported_attr = report_attribute(source_item, destination_item,
                                         attribute_name, prefix=prefix,
                                         force_locked=force_locked, indent=1)
        reported_attrs.append(reported_attr)
    return reported_attrs
