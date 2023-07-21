"""Attributes Module."""
from .add import add_attr
from .attribute_types import MULTI_ATTRIBUTE_TYPES, MULTI_TO_SIMPLE_TYPES, \
    XFORM_ATTRIBUTES, XFORM_ATTS_EXTENDED
from .report import report_attributes

from smks_core.logging import LOGGER, SPACE
import pymel.core as pm
# import traceback
from six import string_types
import random
from smks_core.utils.python import list_tools
from smks_core.utils.maya import decorators
from smks_core.utils.maya import pymel_tools

CHANNELS = tuple('rgb')
JOINT_DISPLAY_NONE = 2


def get_item_attrs(item, ignore_parents_for_multi=False, short_names=False,
                   unlocked=False, user_defined=False):
    """
    Get Item Attrs.

    Returns a list of given item's attributes
    Note: if optional 'ignore_parents_for_multi' argument is set to True,
    the returned list will never contain the multi attributes parent name
    (only it's children).
    """
    if pm.objExists(item) == 0:
        raise NameError(f"given item '{item}' doesn't exist")
    raw_item_attrs = pm.listAttr(item,
                                 keyable=True,
                                 multi=False,
                                 shortNames=short_names,
                                 unlocked=unlocked,
                                 userDefined=user_defined,
                                 visible=True)
    if not raw_item_attrs:
        return []
    item_attrs = []
    if ignore_parents_for_multi:
        for raw_item_attr in raw_item_attrs:
            full_name = '.'.join([item, raw_item_attr])
            parent_attr = pm.addAttr(full_name, q=True, parent=True)
            if raw_item_attr != parent_attr:
                item_attrs.append(raw_item_attr)
    else:
        item_attrs = list(raw_item_attrs)
    return item_attrs


def copy_attributes(source_item, destination_item, copy_value=False):
    """
    Copy attributes.

    From source_item to destination_item
    (and copies the value as well if argument is provided as 'True')
    """
    if pm.objExists(source_item) == 0:
        raise NameError(f"source_item '{source_item}' doesn't exist.")

    if pm.objExists(destination_item) == 0:
        return
        raise NameError(f"destination_item '{destination_item}' doesn't exist.")

    # source_attrs = pm.listAttr(source_item, ud=True, m=False)
    source_attrs = get_item_attrs(source_item)
    if not source_attrs:
        msg = f'No source_attrs found from source_item {source_item}.'
        LOGGER.error(msg)
        raise RuntimeError(msg)

    # output = None
    for source_attr in source_attrs:
        LOGGER.debug("")
        LOGGER.debug(f"source_attr: {source_attr}")

        source_attr_full = '.'.join([source_item, source_attr])
        # Attr Type
        LOGGER.debug("Querying attribute type...")
        attr_type = pm.getAttr(source_attr_full, typ=True)
        LOGGER.debug(f"attr_type: {attr_type}")

        # Attr Value
        LOGGER.debug("Querying attribute value...")
        tmp_value = pm.getAttr(source_attr_full)
        value = tmp_value
        if attr_type in MULTI_ATTRIBUTE_TYPES:
            if isinstance(tmp_value, list):
                value = tuple(tmp_value[0])
        LOGGER.debug(f"value: {value}")

        # Attr Default Value
        LOGGER.debug("Querying default value...")
        default_value = pm.addAttr(source_attr_full, q=True, dv=True)
        LOGGER.debug(f"default_value: {default_value}")

        # Attr Parent
        LOGGER.debug("Querying parent...")
        parent = pm.addAttr(source_attr_full, q=True, p=True)
        LOGGER.debug(f"parent: {parent}")

        LOGGER.debug("Adding:")
        LOGGER.debug(f"attribute name: {source_attr}")
        LOGGER.debug(f"type: {attr_type}")
        LOGGER.debug(f"on item: {destination_item}")

        new_attr = None
        if parent == source_attr:
            if attr_type != 'string':
                pm.addAttr(destination_item, ln=source_attr, at=attr_type)
                new_attr = pm.Attribute(f'{destination_item}.{source_attr}')

                if attr_type in MULTI_ATTRIBUTE_TYPES:
                    LOGGER.debug(f"[!] : source_attr_full '{source_attr_full}' "
                                 f"is a multi attribute. Querying children...")
                    source_sub_attrs = pm.listAttr(source_attr_full, m=True)
                    if source_sub_attrs[0] == source_attr:
                        source_sub_attrs.pop(0)

                    for source_sub_attr in source_sub_attrs:
                        source_sub_attr_full = f'{source_item}.' \
                                               f'{source_sub_attr}'

                        # Sub Attr Type
                        LOGGER.debug("Querying sub attribute type...")
                        sub_attr_type = pm.getAttr(source_sub_attr_full,
                                                   typ=True)
                        LOGGER.debug(f"sub_attr_type: {sub_attr_type}")

                        LOGGER.debug("Adding:")
                        LOGGER.debug(f"attribute name: {source_sub_attr}")
                        LOGGER.debug(f"type: {sub_attr_type}")
                        LOGGER.debug(f"on item: {destination_item}")

                        LOGGER.debug(f"with parent: {source_attr}")

                        pm.addAttr(destination_item, ln=source_sub_attr,
                                   at=sub_attr_type, p=source_attr)
                        new_sub_attr = pm.Attribute(
                            f'{destination_item}.{source_sub_attr}')

            elif attr_type == 'string':
                pm.addAttr(destination_item, ln=source_attr, dt=attr_type)
                new_attr = pm.Attribute(f'{destination_item}.{source_attr}')
            else:
                RuntimeError('No attribute could be created.')

        if pm.objExists(new_attr):
            LOGGER.debug(f"Added new attr: {new_attr}")
            new_attr.set(cb=True, k=True)

            if copy_value:
                LOGGER.debug(f"Copying value {value} on attr of type "
                             f"'{attr_type}'...")
                if attr_type == 'string':
                    new_attr.set(value, type='string')
                elif attr_type in MULTI_ATTRIBUTE_TYPES:
                    new_attr.set(*value)
                    # pm.setAttr(
                    #     destination_attr_full, *value)
                else:
                    new_attr.set(value)

    destination_attrs = get_item_attrs(destination_item)
    list_tools.compare_attribute_lists(source_attrs, destination_attrs)


def split_attr(attr):
    """
    Split Attr.

    Return a list containing single children attributes from any given
    attr example: xxx.rotate --> [xxx.rotateX, xxx.rotateY, xxx.rotateZ].
    """
    LOGGER.debug(f'attr: {attr}')

    elementary_attrs = []
    object_name = attr.split('.')[0]
    attr_type = pm.getAttr(attr, type=True)
    if attr_type in MULTI_ATTRIBUTE_TYPES:
        children_attrs = pm.listAttr(attr, c=True)[1:]
        # LOGGER.debug('children_attrs:')
        for c_attr in children_attrs:
            # LOGGER.debug('    - {}'.format(c_attr))
            e_attr = f'{object_name}.{c_attr}'
            # LOGGER.debug('e_attr: {}'.format(e_attr))
            elementary_attrs.append(e_attr)
    else:
        elementary_attrs.append(attr)
    LOGGER.debug('elementary_attrs:')
    for e_attr in elementary_attrs:
        LOGGER.debug('    - {}'.format(e_attr))
    return elementary_attrs


def lock_attributes(attributes, lock=True, keyable=False, channel_box=True):
    """Lock Attributes."""
    if not attributes:
        raise NameError("No attribute given.")
    for attribute in attributes:
        if not pm.objExists(attribute):
            raise NameError(f"attribute {attribute} doesn't exist")

        LOGGER.debug(f"Locking attribute '{attribute}' (lock={lock}, "
                     f"keyable={keyable}, channelBox={channel_box})")
        pm.setAttr(attribute, lock=lock, keyable=keyable,
                   channelBox=channel_box)


def get_attr_variations(item=None, attr=None, time_range=None, time_step=1):
    """
    Get Att Variations.

    function that returns the variation on an attribute's value over time_range
    by time_step (which is set to 1 by default).
    """
    if not time_range:
        LOGGER.warning('Need to specify a time_range.')
        return None

    if not time_step:
        LOGGER.warning('Need to specify a time_step.')
        return None

    if not item:
        LOGGER.warning('Need to specify an item.')
        return None

    if not attr:
        LOGGER.warning('Need to specify an attr.')
        return None

    attribute = '.'.join([item, attr])
    if not pm.objExists(attribute):
        LOGGER.warning(f'attribute {attribute} does not exist')
        return None

    min_time = time_range[0]
    max_time = time_range[1]

    scaled_min_time = int(min_time * 100)
    scaled_max_time = int(max_time * 100)

    attr_values = []
    for scaled_time in range(scaled_min_time, scaled_max_time):
        LOGGER.debug(f'scaled_time: {scaled_time}')
        time = float(scaled_time) / 100
        LOGGER.debug(f'time: {time}')
        attr_values.append(pm.getAttr(attribute, time=time))

    max_value = max(attr_values)
    min_value = min(attr_values)
    variation_delta = max_value - min_value

    print(f"within the time range {min_time} - {max_time}, attribute "
          f"{attribute} hax a max variation of {variation_delta}.")

    return variation_delta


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


def get_default_value(attribute, new_value):
    """Set Default Value."""
    if not pm.objExists(attribute):
        raise NameError("attribute '{}' doesn't exist.")
    return pm.addAttr(attribute, q=True, dv=new_value)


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


def get_alias_attr(attribute):
    """
    :return: Return the alias attribute if exists or return attribute itself
    :rtype: pm.Attribute
    """
    node = attribute.node()
    alias = pm.aliasAttr(attribute, q=True)
    alias_attr = attribute
    if alias:
        alias_attr = pm.Attribute(f'{node}.{alias}')
    return alias_attr


def get_inMesh_attr(source_shape):
    """
    Return item's inMesh attribute
    Raise an error if given item has more than one shape
    :param source_shape: Maya shape node
    :return: given shape's inMesh attribute
    :rtype: pm.nt.Attribute
    """
    return source_shape.inMesh


def get_outMesh_attr(source_shape):
    """
    Return item's outMesh attribute
    Raise an error if given item has more than one shape
    """
    # item_transform = pymel_tools.get_pymel_item(item_transform)
    # source_shape = shapes.get_shape(item_transform)
    return source_shape.outMesh


# def get_or_add_attr(item, attr_type, attribute_name):
#     try:
#         self.get_attribute(attribute_name)
#     except pm.MayaAttributeError as e:
#         LOGGER.warning('{}, adding it.'.format(e))
#         add_attr(item, attr_type='multi', ln=attribute_name)
