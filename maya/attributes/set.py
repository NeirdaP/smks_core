import random

from pymel import core as pm
from six import string_types

from smks_core.logging import LOGGER, SPACE
from smks_core.maya import pymel_tools, decorators
from smks_core.maya.attributes.add import add_attr


def set_attr_value(attr, value):
    settings = {}
    LOGGER.debug('Getting attr \'{}\' type...'.format(attr))
    attr_type = pm.getAttr(attr, type=True)
    LOGGER.debug('{}attr_type: \'{}\''.format(SPACE, attr_type))
    if attr_type == 'string':
        LOGGER.debug('{}Type string detected!'.format(SPACE * 2))
        settings['type'] = 'string'
    LOGGER.debug('Setting value: {}...'.format(value))
    pm.setAttr(attr, value, **settings)
    return pm.getAttr(attr)


def update_attr(full_attr, value, replace=True):
    """
    Update Attr.

    Check if given attr exists and creates it if not, and then sets it's value
    to given value.
    """
    LOGGER.debug('full_attr: {}'.format(full_attr))

    if not pm.objExists(full_attr):
        LOGGER.debug('{}Creating attr...'.format(SPACE))
        item, attr_name = full_attr.split('.')
        item = pymel_tools.get_pymel_item(item)

        value_type = type(value)
        if value_type in string_types:
            attr = add_attr(item, 'string', attr_name)
            if not replace:
                value = ';'.join([full_attr.get(), value])
        elif value_type is float:
            attr = add_attr(item, 'double', attr_name)
        else:
            raise TypeError(f"Unable to guess attribute type from value_type "
                            f"'{value_type}'.")
    else:
        # attr = full_attr
        attr = full_attr
    attr = pm.Attribute(full_attr)
    LOGGER.debug(f'attr: {attr}')
    LOGGER.debug(f'attr_type: {attr.type()}')

    # Update
    LOGGER.debug(f"{SPACE}Setting value '{value}'...")
    if replace:
        new_value = set_attr_value(attr, value)
    LOGGER.debug(f"{SPACE}new_value: {new_value}")


def set_default_value(attribute, new_value):
    """Set Default Value."""
    if not pm.objExists(attribute):
        raise NameError("attribute '{}' doesn't exist.")
    pm.addAttr(attribute, e=True, dv=new_value)
    return True


def randomize_selection(
        tx=None, ty=None, tz=None,
        rx=None, ry=None, rz=None,
        sx=None, sy=None, sz=None):
    """
    Randomize Selection.

    Function that applies random values on queried transform attributes
    All are off by default.
    """
    items = pm.ls(sl=True, type='transform')
    pm.select(clear=True)

    for item in items:
        translates = pm.xform(item, ws=True, q=True, t=True)
        rotates = pm.xform(item, ws=True, q=True, ro=True)
        scales = pm.xform(item, ws=True, q=True, s=True)

        if tx:
            translates[0] = random.randrange(tx)
        if ty:
            translates[1] = random.randrange(ty)
        if tz:
            translates[2] = random.randrange(tz)
        if rx:
            rotates[0] = random.randrange(rx)
        if ry:
            rotates[1] = random.randrange(ry)
        if rz:
            rotates[2] = random.randrange(rz)
        if sx:
            scales[0] = random.randrange(sx)
        if sy:
            scales[0] = random.randrange(sy)
        if sz:
            scales[0] = random.randrange(sz)

        print(f"Applying translates {translates} to item {item}")
        print(f"Applying rotates {rotates} to item {item}")
        print(f"Applying scales {scales} to item {item}")

        pm.xform(item, ws=True, t=translates)
        pm.xform(item, ws=True, ro=rotates)
        pm.xform(item, ws=True, s=scales)


def show_item_joint_orient(item, keyable=True):
    """Show item joint orient."""
    for axis in 'xyz':
        pm.setAttr('{}.jo{}'.format(item, axis), k=keyable)


@decorators.undoable
def show_items_joint_orient(items, keyable=True):
    """Show items joint orient."""
    for item in items:
        show_item_joint_orient(item, keyable=keyable)


def set_items_rotate_order_for_anim(items):
    """
    Function that prepares rotate order to be displayed in channel box but
    specifically non-keyable to ease animation process.
    """
    for item in items:
        pm.cutKey(item, at='ro')
        pm.setAttr(f'{item}.rotateOrder', lock=False, cb=True, k=False)
