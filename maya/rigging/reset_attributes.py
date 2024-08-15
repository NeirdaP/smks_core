"""Reset Attributes."""
import ast
import traceback

import maya.cmds as mc
import pymel.core as pm

from smks_core.logging import LOGGER, Indent
from smks_core.exceptions import MissingResetAttributeError
from smks_core.maya.attributes.enums import MayaAttributeType
from smks_core.maya.attributes.get import get_item_attrs
from smks_core.maya.naming_conventions.constants import DEFAULT_NAMING_CONVENTION

from smks_core.maya.attributes.add import add_attr
from smks_core.maya.pymel.virtual_instances.get import get_pymel_item

from smks_core.maya.rigging.constants import PM_NON_RESETABLE_ATTRIBUTE_TYPES
from smks_core.maya.rigging.naming import get_reset_attr_name

RESET_ATTR_NAME = get_reset_attr_name()


STORE_TABLE = {'translateX': 'tx',
               'translateY': 'ty',
               'translateZ': 'tz',
               'rotateX': 'rx',
               'rotateY': 'ry',
               'rotateZ': 'rz',
               'scaleX': 'sx',
               'scaleY': 'sy',
               'scaleZ': 'sz'}
DV_TABLE = {'tx': 0.0,
            'ty': 0.0,
            'tz': 0.0,
            'rx': 0.0,
            'ry': 0.0,
            'rz': 0.0,
            'sx': 1.0,
            'sy': 1.0,
            'sz': 1.0,
            'v': True}


def add_resetAttribut(listObj=[], indent=0):
    """
    Add Reset Attribut Feature.

    :param listObj: list of items to reset
    """
    ind = Indent(indent)
    if not listObj:
        listObj = mc.ls(sl=True)

    for obj in listObj:

        # List all keyable attributs
        all_attr = mc.listAttr(obj, k=True, u=True, se=True)
        if all_attr:
            # Remove attribut in use and vector attributs
            valid_attrs = []
            ignored_types = ['double3', 'string', 'float3']
            for attribut in all_attr:
                full_attr = '{}.{}'.format(obj, attribut)
                try:
                    # get attribut's input connections
                    input_connections = mc.listConnections(full_attr, d=False,
                                                           s=True)
                    connections_amount = 0
                    if input_connections:
                        connections_amount = len(input_connections)
                    # get attribute's type
                    typeAt = mc.getAttr(full_attr, type=True)

                    if input_connections or typeAt in ignored_types:
                        continue
                    else:
                        valid_attrs.append(attribut)
                except Exception:
                    traceback.print_exc()

            if not valid_attrs:
                return

            # Create dictionnary
            d_attr = {}
            for attr in valid_attrs:

                full_attr_name = '{}.{}'.format(obj, attr)

                value_rst = round(mc.getAttr(full_attr_name), 4)
                d_attr[attr] = value_rst

            rstAt_val = str(d_attr)

            # Create or update 'resetAttr'
            reset_attr = '{}.resetAttr'.format(obj)
            if mc.objExists(reset_attr):
                mc.setAttr(reset_attr, lock=False)
                mc.setAttr(reset_attr, rstAt_val, lock=True, type='string')
            else:
                mc.addAttr(obj, ln='resetAttr', dt='string')
                mc.setAttr((obj + '.resetAttr'), rstAt_val, lock=True,
                           type='string')


def store_default_values(anim_controllers=[]):
    """Store DEfault Values."""
    # Check given anim_controllers' list
    if not check_anim_controllers_list(anim_controllers=anim_controllers):
        raise RuntimeError('No anim_controller was provided.')

    # Store Every Attribute's Default Value ###
    add_resetAttribut(listObj=anim_controllers)


def get_stored_reset_attr_data(item,
                               naming_convention=DEFAULT_NAMING_CONVENTION):
    """
    :return: Stored Reset Attr Data.
    :rtype: dict
    """
    reset_attr_name = get_reset_attr_name(naming_convention)
    full_name_attr = f'{item}.{reset_attr_name}'
    if not pm.objExists(full_name_attr):
        raise MissingResetAttributeError(f'Item \'{item}\' has no '
                                         f'\'{reset_attr_name}\' attribute.')
    reset_data_attr = pm.PyNode(full_name_attr)
    result = ast.literal_eval(reset_data_attr.get())
    return result


def get_single_attr_data(item, attr, type_exceptions=('string',)):
    full_attr_name = f'{item}.{attr}'
    full_attr = pm.PyNode(full_attr_name)
    attr_type = full_attr.get(type=True)

    tolerance = 0.00001

    if attr_type not in PM_NON_RESETABLE_ATTRIBUTE_TYPES:
        current_value = full_attr.get()

        user_defined = pm.listAttr(full_attr, m=False, v=True, k=True,
                                   shortNames=True, ud=True)
        if user_defined:
            if full_attr.type() in type_exceptions:
                raise TypeError(f'User Defined attribute {full_attr} is of '
                                f'type {full_attr.type()} and will be ignored.')
            default_value = pm.addAttr(full_attr, q=True, dv=True)
            if default_value is None:
                raise ValueError('User Defined attribute\'s Default value is '
                                 'None.')

            low_default = default_value - tolerance
            high_default = default_value + tolerance
            if not low_default < current_value < high_default:
                pm.addAttr(full_attr, e=True, dv=current_value)
                default_value = pm.addAttr(full_attr, q=True, dv=True)
        else:
            default_value = DV_TABLE.get(attr, None)
            if default_value is None:
                raise ValueError(f'Unable to get a proper default_Value for '
                                 f'attr {attr}')

            low_default = default_value - tolerance
            high_default = default_value + tolerance
            if not low_default < current_value < high_default:
                value = full_attr.get()
                return value
    raise RuntimeError(f'Unable to define reset_attr_data for {full_attr}')


def get_reset_attr_data(item, type_exceptions=('string',),
                        naming_convention=DEFAULT_NAMING_CONVENTION, indent=0):
    """Get Reset Attribut Data.
    :param item: item to get reset_attr_data from
    :param naming_convention: naming convention (default Supamonks)
    :param indent: Defines the logging indent (default: 0)
    :return: Every default value that is not default (0, or 1 for scale)
    :rtype: dict
    """
    ind = Indent(indent)

    reset_attr_data = {}

    # get keyable attrs
    attrs = get_item_attrs(item, short_names=True)
    if not attrs:
        return reset_attr_data

    # get string store attribute
    reset_attr_name = get_reset_attr_name(naming_convention)

    # remove reset_attr_name from attrs
    if reset_attr_name in attrs:
        attrs.remove(reset_attr_name)

    # Fill reset_attr dict
    for attr in attrs:
        try:
            value = get_single_attr_data(
                item, attr, type_exceptions=type_exceptions)
            reset_attr_data[attr] = value
        except Exception:
            pass
    return reset_attr_data


def add_reset_data_attr(item, reset_attr_name):
    reset_data_attr = add_attr(item, MayaAttributeType.STRING,
                               ln=reset_attr_name)
    reset_data_attr.set(lock=False)
    return reset_data_attr


def unlock_reset_data_attr(reset_data_attr):
    reset_data_attr.set(lock=True)


def relock_reset_data_attr(reset_data_attr):
    reset_data_attr.set(lock=True)


def get_reset_data_attr(item, naming_convention=DEFAULT_NAMING_CONVENTION):
    reset_attr_name = get_reset_attr_name(naming_convention)
    reset_data_attr_name = '{}.{}'.format(item.name(), reset_attr_name)
    if not mc.objExists(reset_data_attr_name):
        reset_data_attr = add_reset_data_attr(item, reset_attr_name)
    else:
        reset_data_attr = pm.Attribute(reset_data_attr_name)
    return reset_data_attr


def store_reset_attr_data(item, naming_convention=DEFAULT_NAMING_CONVENTION):
    """Store Reset Attribute Data."""
    if not pm.objExists(item):
        raise RuntimeError("item: {} doesn't exist.".format(str(item)))
    item = get_pymel_item(item)

    try:
        # Get reset data dictionnary
        reset_attr_data = get_reset_attr_data(item)
    except Exception as e:
        LOGGER.warning(str(e))
        reset_attr_data = {}

    # Convert it as a string
    str_reset_attr_data = str(reset_attr_data)

    reset_data_attr = get_reset_data_attr(
        item, naming_convention=naming_convention)

    locked = reset_data_attr.get(lock=True)
    if locked:
        unlock_reset_data_attr(reset_data_attr)

    reset_data_attr.set(str_reset_attr_data)
    if locked:
        relock_reset_data_attr(reset_data_attr)
    return True


def store_items_reset_attr_data(items):
    """
    :param items: list of maya items
    """
    warnings = []
    for item in items:
        try:
            store_reset_attr_data(item)
        except Exception as e:
            traceback.print_exc()
            warning = str(e)
            warnings.append(warning)

    if warnings:
        for warning in warnings:
            LOGGER.warning(warning)
        raise RuntimeError(
            'store_items_reset_attr_data on {} items, ended with {} warnings'
            ' (see script editor for more details).'.format(
                len(items), len(warnings)))
    return warnings


def check_anim_controllers_list(anim_controllers=[]):
    """Check anim controllers list."""
    assert anim_controllers, f'Expected anim_controllers, got: ' \
                             f'{anim_controllers}'
    return 1
