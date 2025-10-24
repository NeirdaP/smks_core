import random
from typing import List

from pymel import core as pm
from pymel.core import Attribute
from pymel.core.nodetypes import Transform
from six import string_types

from smks_core.src.smks_utils.logging.constants import SPACE
from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.maya.decorators import undoable
from smks_core.src.maya.nodes.attributes.add import add_attr
from smks_core.src.maya.nodes.attributes.checks import check_input_attrs
from smks_core.src.maya.nodes.xforms.enums import RotateOrder
from smks_core.src.maya.pymel.virtual_instances.get import get_pymel_item
from smks_core.src.smks_utils.python.object_types import check_type


def set_attr_value(attr, value):
    settings = {}
    LOGGER.debug(f'Getting attr \'{attr}\' type...')
    attr_type = pm.getAttr(attr, type=True)
    LOGGER.debug(f'{SPACE}attr_type: \'{attr_type}\'')
    if attr_type == 'string':
        LOGGER.debug(f'{SPACE * 2}Type string detected!')
        settings['type'] = 'string'
    LOGGER.debug(f'Setting value: {value}...')
    pm.setAttr(attr, value, **settings)
    return pm.getAttr(attr)


def update_attr(full_attr, value, replace=True):
    """
    Update Attr.

    Check if given attr exists and creates it if not, and then sets it's value
    to given value.
    """
    LOGGER.debug(f'full_attr: {full_attr}')

    if not pm.objExists(full_attr):
        LOGGER.debug(f'{SPACE}Creating attr...')
        item, attr_name = full_attr.split('.')
        item = get_pymel_item(item)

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
        raise NameError(f"attribute '{attribute}' doesn't exist.")
    pm.addAttr(attribute, e=True, dv=new_value)
    return True


def randomize_selection(tx=None, ty=None, tz=None, rx=None, ry=None, rz=None,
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


@undoable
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


def hide_item(item: Transform):
    if not item:
        LOGGER.warning(f'{item} does not exist.')
        return
    item.v.set(False)


def hide_items(*items):
    for item in items:
        hide_item(item)


def show_item(item: Transform):
    if not item:
        LOGGER.warning(f'{item} does not exist.')
        return
    item.v.set(True)


def show_items(*items):
    for item in items:
        show_item(item)


def set_dest_attr_from_source(source_attr, dest_attr, force=False):
    """
    Set dest_attr's value with source_attr's value without connecting them.
    """
    value = pm.getAttr(source_attr)
    locked = pm.getAttr(dest_attr, lock=True)
    if locked and force:
        if force:
            pm.setAttr(dest_attr, lock=False)
            pm.setAttr(dest_attr, value)
            pm.setAttr(dest_attr, lock=True)
    if not locked:
        pm.setAttr(dest_attr, value)


def set_dest_attrs_from_source_attrs(source_attrs: List[Attribute],
                                     dest_attrs: List[Attribute],
                                     force: bool=False):
    """Update attributes."""
    check_input_attrs(source_attrs, dest_attrs)
    [set_dest_attr_from_source(s, d, force=force) for s, d in zip(source_attrs,
                                                                  dest_attrs)]


def set_transform_rotate_order(transform, rotate_order: RotateOrder):
    check_type(rotate_order, RotateOrder, 'rotate_order')
    transform.ro.set(rotate_order.value)
