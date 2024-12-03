"""Reset Attributes."""
import ast
import traceback
from typing import List, Dict, Any

import pymel.core as pm
from maya import cmds
from pymel.core.nodetypes import Transform

from smks_core.logging import LOGGER, Indent
from smks_core.exceptions import MissingResetAttributeError
from smks_core.maya.attributes.enums import MayaAttributeType
from smks_core.maya.attributes.get import get_item_attrs
from smks_core.maya.attributes.lock import (ensure_attribute_is_unlocked,
                                            restore_attribute_lock_state)
from smks_core.maya.naming_conventions.constants import (
    DEFAULT_NAMING_CONVENTION)

from smks_core.maya.attributes.add import add_attr
from smks_core.maya.naming_conventions.naming_convention import \
    NamingConvention
from smks_core.maya.pymel.virtual_instances.get import get_pymel_item

from smks_core.maya.rigging.constants import PM_NON_RESETABLE_ATTRIBUTE_TYPES
from smks_core.maya.rigging.naming import get_reset_attr_name
from smks_core.python.dicts import print_dict
from smks_core.python.object_types import check_type
from smks_core.python.serialization import serialize_dict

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


def add_reset_attr(listObj):
    """
    Add Reset Attribut Feature.

    :param listObj: list of items to reset
    """
    if not listObj:
        listObj = cmds.ls(sl=True)

    for obj in listObj:

        # List all keyable attributs
        all_attr = cmds.listAttr(obj, k=True, u=True, se=True)
        if all_attr:
            # Remove attribut in use and vector attributs
            valid_attrs = []
            ignored_types = ['double3', 'string', 'float3']
            for attribut in all_attr:
                full_attr = '{}.{}'.format(obj, attribut)
                try:
                    # get attribut's input connections
                    input_connections = cmds.listConnections(full_attr, d=False,
                                                           s=True)
                    connections_amount = 0
                    if input_connections:
                        connections_amount = len(input_connections)
                    # get attribute's type
                    typeAt = cmds.getAttr(full_attr, type=True)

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

                value_rst = round(cmds.getAttr(full_attr_name), 4)
                d_attr[attr] = value_rst

            rstAt_val = str(d_attr)

            # Create or update 'resetAttr'
            reset_attr = '{}.resetAttr'.format(obj)
            if cmds.objExists(reset_attr):
                cmds.setAttr(reset_attr, lock=False)
                cmds.setAttr(reset_attr, rstAt_val, lock=True, type='string')
            else:
                cmds.addAttr(obj, ln='resetAttr', dt='string')
                cmds.setAttr((obj + '.resetAttr'), rstAt_val, lock=True,
                           type='string')


def store_default_values(anim_controllers=[]):
    """Store Default Values."""
    # Check given anim_controllers' list
    if not check_anim_controllers_list(anim_controllers=anim_controllers):
        raise RuntimeError('No anim_controller was provided.')

    # Store Every Attribute's Default Value ###
    add_reset_attr(listObj=anim_controllers)


def get_stored_reset_attr_data(
        item: str,
        naming_convention: NamingConvention=DEFAULT_NAMING_CONVENTION) -> Dict[str, Any]:
    """
    Retrieves the stored reset attribute data for a given item, formatted
    according to the naming convention.

    Args:
        item (str): The name of the item for which to retrieve the reset
        attribute data.
        naming_convention (NamingConvention, optional): The naming convention
        to use when constructing the attribute name. Defaults to
        `DEFAULT_NAMING_CONVENTION`.

    Returns:
        Dict[str, Any]: A dictionary where each key is an attribute name (str)
        and the value is the reset value.

    Raises:
        MissingResetAttributeError: If the specified item does not have the
        required reset attribute.
    """
    reset_attr_name = get_reset_attr_name(naming_convention)
    full_name_attr = f'{item}.{reset_attr_name}'
    if not pm.objExists(full_name_attr):
        raise MissingResetAttributeError(f'Item \'{item}\' has no '
                                         f'\'{reset_attr_name}\' attribute.')
    reset_data_attr = pm.PyNode(full_name_attr)
    print(f'reset_data_attr: {reset_data_attr}')
    value = reset_data_attr.get()
    print(f'value: {value} ({type(value)})')
    if value:
        result = ast.literal_eval(value)
        print(f'result: {result} ({type(result)})')
        return result
    else:
        return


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


def get_reset_data_dict(item, type_exceptions=('string',),
                        naming_convention=DEFAULT_NAMING_CONVENTION) -> dict:
    """
    Get Reset Attribute Data.
    Args:
        item: item to get reset_attr_data from
        type_exceptions: item types to ignore
        naming_convention: naming convention (default Supamonks)

    Returns:
        Every default value that is not default (0, or 1 for scale)

    """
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
            value = get_single_attr_data(item, attr,
                                         type_exceptions=type_exceptions)
            reset_attr_data[attr] = value
        except Exception:
            pass
    return reset_attr_data


def add_reset_data_attr(item, reset_attr_name):
    reset_data_attr = add_attr(item, MayaAttributeType.STRING,
                               ln=reset_attr_name)
    reset_data_attr.set(lock=False)
    return reset_data_attr


def get_reset_data_attribute(item, naming_convention=DEFAULT_NAMING_CONVENTION):
    reset_attr_name = get_reset_attr_name(naming_convention)
    reset_data_attr_name = f'{item}.{reset_attr_name}'
    if not cmds.objExists(reset_data_attr_name):
        reset_data_attr = add_reset_data_attr(item, reset_attr_name)
    else:
        reset_data_attr = pm.Attribute(reset_data_attr_name)
    return reset_data_attr


def store_reset_data(item: str, data: dict,
                     naming_convention=DEFAULT_NAMING_CONVENTION):
    """
    Store any reset value in the default value of the custom attributes and
    as a serialized dict in a custom string attribute for other maya defined
    attributes.
    Args:
        item:
        data:
        naming_convention:

    Returns:

    """
    user_defined_attributes = cmds.listAttr(item, ud=True)

    filtered_data = {}
    for attribute_name, value in data.items():
        if (user_defined_attributes
                and attribute_name in user_defined_attributes):
            full_attr = f'{item}.{attribute_name}'
            print(f'Storing value {value} directly into user defined '
                  f'attribute {full_attr}\'s dv.')
            cmds.addAttr(full_attr, e=True, dv=value)
        else:
            attr_short_name = cmds.attributeQuery(attribute_name, node=item,
                                                  shortName=True)
            print(f'Adding {attr_short_name}: {value} to the filtered_data.')
            filtered_data[attr_short_name] = value  # store only short name

    print_dict(filtered_data, 'filtered_data')

    if filtered_data:
        # get data attr as a Pymel Attribute
        attr = get_reset_data_attribute(item,
                                        naming_convention=naming_convention)
        stored_data = get_stored_reset_attr_data(item,
                naming_convention=naming_convention)
        print(f'stored_data: {stored_data}')
        attr_name = f'{attr}'  # turn it into a str to use it with cmds

        lock_state = ensure_attribute_is_unlocked(attr_name)  # unlock data attr

        if stored_data:
            new_data = stored_data.copy()
            new_data.update(filtered_data)
        else:
            new_data = filtered_data.copy()

        serialized_data = serialize_dict(new_data)  # turn dict it into str

        print(f'storing serialized data: {serialized_data}')

        print(f'cmds.setAttr(\'{attr}\', {serialized_data}, type="string")')
        pymel_attr = pm.PyNode(attr)
        pymel_attr.set(serialized_data)
        # cmds.setAttr(attr, filtered_data, type="string")  # set data attr

        restore_attribute_lock_state(attr_name, lock_state)  # relock data attr


def get_reset_data_dict_from_item(
        item: str,
        naming_convention: NamingConvention=DEFAULT_NAMING_CONVENTION) -> Dict[str, Any]:
    try:
        # Get reset data dictionary
        data = get_reset_data_dict(item, naming_convention=naming_convention)
    except Exception as e:
        LOGGER.warning(str(e))
        data = {}
    return data


def store_reset_data_for_all_attributes(
        item: str,
        naming_convention: NamingConvention=DEFAULT_NAMING_CONVENTION):
    """Store Reset Attribute Data."""
    if not pm.objExists(item):
        raise RuntimeError(f'item: {item} doesn\'t exist.')
    data = get_reset_data_dict_from_item(item,
                                         naming_convention=naming_convention)
    return store_reset_data(f'{item}', data)


def store_items_reset_attr_data(
        items: List[Transform],
        naming_convention=DEFAULT_NAMING_CONVENTION) -> List[str]:
    """

    Args:
        items: list of maya items
        naming_convention:

    Returns:
        List of potential warnings.
    """
    warnings = []
    for item in items:
        try:
            store_reset_data_for_all_attributes(f'{item}', naming_convention)
        except Exception as e:
            traceback.print_exc()
            warning = str(e)
            warnings.append(warning)

    if warnings:
        for warning in warnings:
            LOGGER.warning(warning)
        raise RuntimeError(
            f'store_items_reset_attr_data on {len(items)} items, ended with '
            f'{len(warnings)} warnings (see script editor for more details).')
    return warnings


def check_anim_controllers_list(anim_controllers=[]):
    """Check anim controllers list."""
    assert anim_controllers, f'Expected anim_controllers, got: ' \
                             f'{anim_controllers}'
    return 1
