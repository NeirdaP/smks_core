from maya import cmds as mc
from pymel import core as pm

from smks_core.exceptions import MissingResetAttributeError

from smks_core.logging import LOGGER, get_

from smks_core.maya.animation import ANIM_CURVE_TYPES
from smks_core.maya.attributes.attribute_types import XFORM_ATTRIBUTES
from smks_core.maya.attributes.get import get_item_attrs
from smks_core.maya.decorators import undoable
from smks_core.maya.rigging.connections import get_incoming_connections
from smks_core.maya.rigging.reset_attributes import (
    get_stored_reset_attr_data)
from smks_core.maya.attributes.reset import get_xform_default_value
from smks_core.python.time import measure_elapsed_time


def get_reset_value(full_attr, reset_attr_data, is_user_defined: bool,
                    type_exceptions=('string',)):
    """
    Get reset value either from reset_attr_data, or from attribute type default
     values.
    """

    if not isinstance(is_user_defined, bool):
        raise ValueError(
            'Expected an is_user_defined argument of type bool, got: {}'
            .format(type(is_user_defined)))

    if full_attr.type() in type_exceptions:
        raise TypeError('Attribute {} is of exception type: {}.'.format(
            full_attr, full_attr.type()))
    else:
        attr_name = full_attr.attrName()

        if is_user_defined:
            reset_value = pm.addAttr(full_attr, q=True, dv=True)
        else:
            reset_value = reset_attr_data.get(attr_name, None)
            if reset_value is None:
                if attr_name in XFORM_ATTRIBUTES:
                    reset_value = get_xform_default_value(attr_name)
                else:
                    raise RuntimeError(
                        'Unable to define reset_value for attribute \'{}\' '
                        'type ({}).'.format(attr_name, full_attr.type()))
    return reset_value


@undoable
def reset_item_attrs(item, attr_exceptions=(), type_exceptions=('string',)):
    """Reset given item's attributes."""

    # type_exceptions = ('string',)
    attr_exceptions = list(attr_exceptions)
    kwargs = {'short_names': True, 'unlocked': True}

    all_attrs = get_item_attrs(item, **kwargs)
    amount = len(all_attrs)

    kwargs['user_defined'] = True
    user_attrs = get_item_attrs(item, **kwargs)

    try:
        reset_attr_data = get_stored_reset_attr_data(item)
    except MissingResetAttributeError as e:
        reset_attr_data = {}
        LOGGER.warning(e)

    # Adding exceptions for visibility
    for _ in ('v', 'visibility'):
        if _ not in attr_exceptions:
            attr_exceptions.append(_)

    # List user attributes
    user_attributes = pm.listAttr(item, k=True, ud=True)

    reset = []
    skipped = []
    for i, attr in enumerate(all_attrs):
        try:
            full_attr = pm.PyNode(f'{item}.{attr}')
            # Check if type is in type exceptions
            if full_attr.type() in type_exceptions:
                raise TypeError(f'{attr} is of a type_exception '
                                f'({full_attr.type()}).')

            # check if attr is in attr_exceptions
            elif attr in attr_exceptions:
                raise AttributeError('{} is an attr_exception.'.format(attr))
            else:
                # get reset value
                reset_value = get_reset_value(
                    full_attr,
                    reset_attr_data,
                    is_user_defined=attr in user_attributes,
                    type_exceptions=type_exceptions)

                for flag in ('lock',):
                    info = pm.getAttr(full_attr, **{flag: True})
                    if pm.getAttr(full_attr, **{flag: True}):
                        raise RuntimeError(f'{attr} is locked.')

                # connections = pm.listConnections(full_attr)
                connections = get_incoming_connections(full_attr)
                if connections:
                    for source_plug, dest_plug in connections:
                        source_type = source_plug.node().type()
                        if source_type not in ANIM_CURVE_TYPES:
                            raise RuntimeError(
                                f'{attr} is connected to a node of type '
                                f'{source_type}. Only Animation Curve '
                                f'connections are allowed.')

            full_attr.set(reset_value)
            pm.setKeyframe(item, attribute=attr, t=[pm.currentTime(),
                                                    pm.currentTime()])
            reset.append(attr)
        except Exception as e:
            LOGGER.warning(f'Skipping attr {attr} because: {e}')
            skipped.append(attr)

    if reset:
        LOGGER.info(f'Successfully reset {len(reset)}/{amount} attributes.')

    if skipped:
        LOGGER.info(f'Skipped {len(skipped)}/{amount} attributes:')
        for skipped_attr in skipped:
            LOGGER.info(f'{get_(1)}- {skipped_attr}')
    return True

    # mc.headsUpMessage(message)


@measure_elapsed_time
@undoable
def reset_items_attrs(items, attr_exceptions=()):
    """Reset given items' attributes."""
    if not items:
        return 0
    items_amount = len(items)
    amount = 0

    mc.progressWindow(
        title='Resetting Attributes...', isInterruptable=True,
        maxValue=items_amount)

    for i, item in enumerate(items):
        mc.progressWindow(
            edit=True, progress=i, status='Item: {}/{}'.format(
                i, items_amount))
        if reset_item_attrs(item, attr_exceptions=attr_exceptions):
            amount += 1
    message = '{}reset {}/{} item{}.'.format(
        'Successfully ' * (amount > 0), amount, items_amount, 's' * (
            items_amount > 1))
    mc.progressWindow(endProgress=1)
    LOGGER.info(message)
    mc.headsUpMessage(message, time=3)
    return amount
