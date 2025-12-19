from typing import Dict, Any, List

from maya import cmds
from pymel import core as pm

from smks_core.src.exceptions import MissingResetAttributeError


from smks_core.src.smks_utils.python import check_type
from smks_core.src.smks_utils.python.time import measure_elapsed_time
from smks_core.src.smks_utils.logging.utils import get_
from smks_core.src.smks_utils.logging import LOGGER

from smks_core.src.maya.animation import ANIM_CURVE_TYPES
from smks_core.src.maya.decorators import undoable
from smks_core.src.maya.core.nodes.attributes.validator_utils import validate_attribute
from smks_core.src.maya.core.nodes.attributes.constants import XFORM_ATTRIBUTES
from smks_core.src.maya.core.nodes.attributes.get.pymel import get_node_attrs
from smks_core.src.maya.core.nodes.attributes.reset_utils import (get_xform_reset_value,
                                                                  get_stored_reset_attr_data)

from smks_core.src.maya.rigging.connections import get_incoming_connections



def get_reset_value(full_attr: pm.Attribute,
                    reset_attr_data: Dict[str, Any],
                    is_user_defined: bool,
                    type_exceptions: List[str]=None):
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


@undoable
def reset_item_attrs(item, attr_exceptions=(), type_exceptions=('string',)):
    """Reset given item's attributes."""

    # type_exceptions = ('string',)
    attr_exceptions = list(attr_exceptions)
    kwargs = {'short_names': True, 'unlocked': True}

    all_attrs = get_node_attrs(item, **kwargs)
    amount = len(all_attrs)

    kwargs['user_defined'] = True
    user_attrs = get_node_attrs(item, **kwargs)

    try:
        reset_attr_data = get_stored_reset_attr_data(item)
        if reset_attr_data is None:
            reset_attr_data = {}
    except MissingResetAttributeError as e:
        LOGGER.warning(f'Unable to get stored_reset_attr_data: {e}')
        reset_attr_data = {}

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
            full_attr_name = f'{item}.{attr}'
            full_attr = pm.PyNode(full_attr_name)
            # Check if type is in type exceptions
            if full_attr.type() in type_exceptions:
                raise TypeError(f'{attr} is of a type_exception '
                                f'({full_attr.type()}).')

            # check if attr is in attr_exceptions
            elif attr in attr_exceptions:
                raise AttributeError(f'{attr} is an attr_exception.')
            else:
                # get reset value
                reset_value = get_reset_value(
                    full_attr,
                    reset_attr_data,
                    is_user_defined=attr in user_attributes,
                    type_exceptions=type_exceptions)

                validate_attribute(full_attr_name)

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


@measure_elapsed_time
@undoable
def reset_items_attrs(items, attr_exceptions=()):
    """Reset given items' attributes."""
    if not items:
        return 0
    items_amount = len(items)
    amount = 0

    cmds.progressWindow(
        title='Resetting Attributes...', isInterruptable=True,
        maxValue=items_amount)

    for i, item in enumerate(items):
        cmds.progressWindow(
            edit=True, progress=i, status='Item: {}/{}'.format(
                i, items_amount))
        if reset_item_attrs(item, attr_exceptions=attr_exceptions):
            amount += 1
    message = '{}reset {}/{} item{}.'.format(
        'Successfully ' * (amount > 0), amount, items_amount, 's' * (
            items_amount > 1))
    cmds.progressWindow(endProgress=1)
    LOGGER.info(message)
    cmds.headsUpMessage(message, time=3)
    return amount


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
