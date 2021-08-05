import logging
import pymel.core as pm
from smks_core.utils.maya import attributes
from smks_core.pipe import lib

SPACE = ' ' * 4


def compute_vray_attr_value(asset_name, asset_type):
    values = [
        'ASSETNAME={}'.format(asset_name),
        'TYPENAME={}'.format(asset_type),
        '{}=sel'.format(asset_name),
    ]
    logging.debug('values: {}'.format(values))
    return ';'.join(values)


def get_item_vray_user_attr_name(item):
    """
    Return a string value build from given item name and official
    vrayUserAttribute name
    """
    attr = lib.VRAY_ATTR
    item_vray_user_attr_name = '{}.{}'.format(item, attr)
    return item_vray_user_attr_name


def get_item_vray_user_attr(item):
    """
    Return a pymel object of items vrayUserAttribute if it exists, and raise an
    error if not.
    """
    attr_name = get_item_vray_user_attr_name(item)
    item_vray_user_attr = pm.Attribute(attr_name)
    return item_vray_user_attr


def update_vray_attr(item, asset_name='', asset_type=''):
    """Update item's Vray Attribute."""
    # Get  attr full name
    vray_user_attr = get_item_vray_user_attr_name(item)

    # Update
    logging.debug("Updating vray_user_attr: '{}'...".format(vray_user_attr))
    value = compute_vray_attr_value(
        asset_name=asset_name, asset_type=asset_type)
    logging.debug('value: {}'.format(value))
    attributes.update_attr(vray_user_attr, value)
    return vray_user_attr


def get_vray_attr_value(item):
    vray_attr = get_item_vray_user_attr(item)
    return vray_attr.get()


def update_vray_attr_sub_value(item, searched_key, new_value):
    vray_user_attr = get_item_vray_user_attr(item)
    previous_value = get_vray_attr_value(item)
    logging.info('previous_value: {}'.format(previous_value))
    sub_values = previous_value.split(';')
    new_value = ''
    for i, sub_value in enumerate(sub_values):
        logging.info('{}- {}'.format(SPACE, sub_value))
        key, value = sub_value.split('=')
        if key == searched_key:
            sub_values[i] = '{}={}'.format(key, new_value)
        else:
            sub_value
    logging.info('new_value: {}'.format(new_value))
    if previous_value == new_value:
        logging.warning('previous and new values are identical!')

    attributes.update_attr(vray_user_attr, new_value)
