from pymel import core as pm

from smks_core.src.smks_utils.logging.constants import SPACE
from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.pymel.core.nodes.attributes.utils import update_attr

from smks_core.src.pipe.constants import VRAY_ATTR


def get_item_vray_user_attr_name(item):
    """
    Return a string value build from given item name and official
    vrayUserAttribute name
    """
    attr = VRAY_ATTR
    item_vray_user_attr_name = f'{item}.{attr}'
    return item_vray_user_attr_name


def get_item_vray_user_attr(item):
    """
    Return a pymel object of items vrayUserAttribute if it exists, and raise an
    error if not.
    :param item: Maya item
    :return: Maya Pymel Attribute instance
    :rtype: pm.Attribute
    """
    attr_name = get_item_vray_user_attr_name(item)
    item_vray_user_attr = pm.Attribute(attr_name)
    return item_vray_user_attr


def get_vray_attr_value(item):
    vray_attr = get_item_vray_user_attr(item)
    return vray_attr.get()


def update_vray_attr_sub_value(item, searched_key, new_sub_value):
    vray_user_attr = get_item_vray_user_attr(item)
    LOGGER.info(f'vray_user_attr: {vray_user_attr}')

    previous_value = get_vray_attr_value(item)
    LOGGER.info(f'previous_value: {previous_value}')

    value_dict = {}
    for sub_value in previous_value.split(';'):
        LOGGER.info(f'{SPACE}- {sub_value}')
        split_parts = sub_value.split('=')
        LOGGER.info('{}split_parts: {}'.format(SPACE * 2, split_parts))
        key, value = split_parts
        if key == searched_key:
            value_dict[key] = new_sub_value
        else:
            value_dict[key] = value
    if searched_key not in list(value_dict.keys()):
        value_dict[searched_key] = new_sub_value

    new_parts = []
    for key, value in value_dict.items():
        new_parts.append('{}={}'.format(key, value))
    LOGGER.info('new_parts: {}'.format(new_parts))

    new_value = ';'.join(new_parts)
    LOGGER.info('new_value: {}'.format(new_value))
    if previous_value == new_value:
        LOGGER.warning('previous and new values are identical!')

    LOGGER.info('Updating vray_user_attr \'{}\' with new_value: {}'.format(
        vray_user_attr, new_value))
    update_attr(vray_user_attr, new_value)
