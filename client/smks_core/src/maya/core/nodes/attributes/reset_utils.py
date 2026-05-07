# Maya
from typing import Any

from maya import cmds
from pymel import core as pm

from smks_core.src.exceptions import MissingResetAttributeError
from smks_core.src.maya.core.nodes.attributes import XFORM_ATTRIBUTES

from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.smks_utils.python import (check_type, deserialize_dict,
                                             measure_elapsed_time)

from smks_core.src.maya.animation import ANIM_CURVE_TYPES
from smks_core.src.maya.core.decorators import undoable
from smks_core.src.maya.naming_conventions.constants import (
    DEFAULT_NAMING_CONVENTION)
from smks_core.src.maya.core.nodes.attributes.constants import XFORM_ATTRIBUTES
from smks_core.src.maya.core.nodes.attributes.enums import MayaAttributeType
from smks_core.src.maya.rigging.naming import get_reset_attr_name


DEFAULT_RESET_ATTR = get_reset_attr_name(DEFAULT_NAMING_CONVENTION)


def get_stored_reset_attr_data(
        item: str, reset_attr_name: str=DEFAULT_RESET_ATTR) -> dict:
    """

    Args:
        item:
        reset_attr_name:

    Returns:

    """
    reset_data_attr = f'{item}.{reset_attr_name}'
    if not cmds.objExists(reset_data_attr):
        raise MissingResetAttributeError(f'Item \'{item}\' has no '
                                         f'\'{reset_attr_name}\' attribute.')
    reset_data_attr_value = cmds.getAttr(reset_data_attr) or ''
    if not reset_data_attr_value:
        return {}
    return deserialize_dict(reset_data_attr_value)


def get_attr_exceptions(user_attr_exceptions) -> list[str]:
    # Adding exceptions for visibility
    attr_exceptions = set(user_attr_exceptions)
    attr_exceptions.update({'v', 'visibility'})
    return list(attr_exceptions)


def get_reset_value(attr: str,
                    type_exceptions=(MayaAttributeType.STRING, )) -> float:
    """
    Get reset value either from reset_attr_data, or from attribute type default
     values.
    """
    LOGGER.info(f'Getting reset value for: {attr}...')
    attr_type = cmds.getAttr(attr, type=True)
    if attr_type in type_exceptions:
        raise TypeError(f'Attribute {attr} is of exception type: {attr_type}.')
    else:
        item, attr_name = attr.split('.')

        if attr_name in (cmds.listAttr(item, userDefined=True) or []):
            return cmds.addAttr(attr, q=True, dv=True)
        else:
            try:
                reset_attr_data = get_stored_reset_attr_data(item)
            except MissingResetAttributeError as e:
                reset_attr_data = {}

            reset_value = reset_attr_data.get(attr_name, None)
            if reset_value is None:
                if attr_name in XFORM_ATTRIBUTES:
                    return get_xform_default_value(attr_name)
                else:
                    raise RuntimeError(f'Unable to define reset_value for '
                                       f'attribute \'{attr_name}\' type '
                                       f'({attr_type}).')
            else:
                return reset_value


def reset_attribute(item: str, attr: str,
                    type_exceptions=(MayaAttributeType.STRING, )):
    full_attr = f'{item}.{attr}'
    LOGGER.info(f'full_attr: {full_attr}')

    reset_value = get_reset_value(full_attr, type_exceptions=type_exceptions)
    LOGGER.info(f'reset_value: {reset_value}')

    connections = cmds.listConnections(full_attr, s=True, d=False) or []
    if connections:
        LOGGER.info(f'{attr} has incoming connections!')
        for connection in connections:
            connection_type = cmds.objectType(connection)
            LOGGER.info(f'connection: {connection} type: {connection_type}')
            if connection_type in ANIM_CURVE_TYPES:
                LOGGER.info(f'incoming connection: {connection} is an '
                            f'animation curve.')
                cmds.setAttr(full_attr, reset_value)


def reset_item_attrs(item: str, user_attr_exceptions: list[str]=None,
                     type_exceptions=(MayaAttributeType.STRING, )):
    """

    Args:
        item:
        user_attr_exceptions:
        type_exceptions:

    Returns:

    """
    check_type(user_attr_exceptions, list, 'user_attr_exceptions')

    kwargs = {'shortNames': True, 'unlocked': True, 'visible': True,
              'multi': False, 'keyable': True}
    item_attrs = cmds.listAttr(item, userDefined=False, **kwargs) or []

    LOGGER.info(f'item_attrs: {item_attrs}')
    # user_attrs = cmds.listAttr(item, userDefined=True, **kwargs) or []

    attr_exceptions = {'v', 'visibility'}  # add permanent exceptions
    attr_exceptions.update(user_attr_exceptions or [])
    LOGGER.info(f'attr_exceptions: {attr_exceptions}')

    attrs_to_reset = set(item_attrs) - attr_exceptions
    attrs_to_reset = [_ for _ in attrs_to_reset
                      if cmds.getAttr(f'{item}.{_}', type=True)
                      not in type_exceptions]

    for attr in attrs_to_reset:
        reset_attribute(item, attr, type_exceptions)


def get_custom_reset_value(node: str, attr_name: str):
    for arg in ((node, 'node'), (attr_name, 'attr_name')):
        if '.' in arg:
            raise NameError('Expected an attribute name without any dot, '
                            f'got: {arg}.')

    reset_data = get_stored_reset_attr_data(node)
    if reset_data:
        custom_value = reset_data.get(attr_name)
        if custom_value:
            return custom_value


def get_xform_default_value(attr_name: str):
    scale_attrs = ('sx', 'sy', 'sz', 'scaleX', 'scaleY', 'scaleZ')
    return 1 if attr_name in scale_attrs else 0


def get_xform_reset_value(node: str, attr_name: str):
    default_value = get_xform_default_value(attr_name)
    custom_value = get_custom_reset_value(node, attr_name)
    return custom_value if custom_value else default_value


@measure_elapsed_time
@undoable
def reset_items_attrs(items, attr_exceptions: set=None):
    """Reset given items' attributes."""
    if not items:
        return 0

    items_amount = len(items)
    amount = 0

    cmds.progressWindow(title='Resetting Attributes...', isInterruptable=True,
                        maxValue=items_amount)

    for i, item in enumerate(items):
        cmds.progressWindow(edit=True, progress=i,
                            status=f'Item: {i}/{items_amount}')
        if reset_item_attrs(item, user_attr_exceptions=attr_exceptions):
            amount += 1

    cmds.progressWindow(endProgress=1)

    outcome = 'Successfully ' * (amount > 0)
    plural = 's' * (items_amount > 1)
    message = f'{outcome}reset {amount}/{items_amount} item{plural}.'
    LOGGER.info(message)
    cmds.headsUpMessage(message, time=3)
    return amount


def get_reset_value_bis(full_attr: pm.Attribute,
                        reset_attr_data: dict[str, Any],
                        is_user_defined: bool,
                        type_exceptions: list[str] = None):
    """
    Get reset value either from reset_attr_data, or from attribute type default
     values.
    Args:
        full_attr:
        reset_attr_data:
        is_user_defined:
        type_exceptions:

    Returns:

    """
    check_type(is_user_defined, bool, 'is_user_defined')

    if type_exceptions is None:
        type_exceptions = ['string', ]

    node = full_attr.node()
    attr_type = full_attr.type()
    attr_name = full_attr.attrName()

    if attr_type in type_exceptions:
        raise TypeError(f'Attribute {full_attr} is of exception type: '
                        f'{attr_type}.')
    else:
        if is_user_defined:
            reset_value = pm.addAttr(full_attr, q=True, dv=True)
        else:
            if attr_name in XFORM_ATTRIBUTES:
                reset_value = get_xform_reset_value(node, attr_name)
            else:
                raise RuntimeError(f'Unable to define reset_value for '
                                   f'attribute \'{attr_name}\' type '
                                   f'({full_attr.type()}).')
    LOGGER.info(f'Got reset_value: {reset_value} for attribute: {full_attr}')
    return reset_value


def remove_empty_message_attributes(node: str) -> list[str]:
    """
    Delete any user defined message attribute that has no connection
    whatsoever (either in-coming or out-coming).
    Args:
        node:

    Returns:

    """
    # LOGGER.info("")
    # LOGGER.info(f"Deleting all message attributes from: {node=}")
    attrs = cmds.listAttr(node, at="message", ud=True) or []
    # LOGGER.info(f"\tFound {len(attrs)}:")
    deleted_attributes = []
    for attr in attrs:
        full_attr = f"{node}.{attr}"
        # LOGGER.info(f"\t{full_attr=}")
        connections = cmds.listConnections(full_attr) or []

        if connections:
            # LOGGER.info(f"\t\t{full_attr} has {len(connections)}: "
            #             f"{connections=}")
            # LOGGER.info(f"\t\t\tSkipping: {full_attr=}...")
            continue

        # LOGGER.info(f"\t\t\t{full_attr} has no connection")
        # LOGGER.info(f"\t\t\tDeleting: {full_attr=}...")
        try:
            cmds.deleteAttr(full_attr)
            deleted_attributes.append(full_attr)
        except RuntimeError as e:
            LOGGER.error(str(e))
    return deleted_attributes
