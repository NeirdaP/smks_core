"""Reset Attributes."""
# Standard Libraries
import ast
import traceback
from typing import Any

# Maya
from maya import cmds

# Pymel
import pymel.core as pm

# Core - Utils
from smks_core.src.smks_utils.python.serialization import serialize_dict

from smks_core.src.maya.naming_conventions.constants import (
    DEFAULT_NAMING_CONVENTION)
from smks_core.src.maya.naming_conventions.maya_naming_convention import (
    MayaNamingConvention)

from smks_core.src.maya.core.nodes.attributes.lock_utils import (
    ensure_attribute_is_unlocked, restore_attribute_lock_state)
from smks_core.src.maya.core.nodes.attributes.reset_utils import (
    get_stored_reset_attr_data)
from smks_core.src.maya.rigging.naming import get_reset_attr_name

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


def _get_stored_reset_attr_data(
        item: str,
        naming_convention: MayaNamingConvention=None) -> dict[str, Any] | None:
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
    if naming_convention is None:
        naming_convention = DEFAULT_NAMING_CONVENTION
    reset_attr_name = get_reset_attr_name(naming_convention)
    full_name_attr = f'{item}.{reset_attr_name}'
    if not pm.objExists(full_name_attr):
        return None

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
            cmds.addAttr(full_attr, e=True, dv=value)
        else:
            attr_short_name = cmds.attributeQuery(attribute_name, node=item,
                                                  shortName=True)
            filtered_data[attr_short_name] = value  # store only short name


    if filtered_data:
        # get data attr as a Pymel Attribute
        reset_attr_name = get_reset_attr_name(naming_convention)
        stored_data = get_stored_reset_attr_data(
                item, reset_attr_name=reset_attr_name)

        lock_state = ensure_attribute_is_unlocked(reset_attr_name)  # unlock data attr

        if stored_data:
            new_data = stored_data.copy()
            new_data.update(filtered_data)
        else:
            new_data = filtered_data.copy()

        serialized_data = serialize_dict(new_data)  # turn dict it into str

        pymel_attr = pm.PyNode(reset_attr_name)
        pymel_attr.set(serialized_data)
        # cmds.setAttr(attr, filtered_data, type="string")  # set data attr

        restore_attribute_lock_state(reset_attr_name, lock_state)  # relock data attr


def check_anim_controllers_list(anim_controllers=[]):
    """Check anim controllers list."""
    assert anim_controllers, f'Expected anim_controllers, got: ' \
                             f'{anim_controllers}'
    return 1
