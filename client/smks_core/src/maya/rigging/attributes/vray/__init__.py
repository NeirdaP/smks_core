from pymel import core as pm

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


