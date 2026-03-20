# Maya
from maya import cmds
import pymel.core as pm

# Core - Logging
from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.smks_utils.logging.indent import Indent

# Core - Maya
from smks_core.src.maya.core.nodes.naming.utils import (
    get_items_from_name_pattern)
from smks_core.src.maya.naming_conventions.supamonks import (
    ANIMATION_CONTROLLERS_SET)
from smks_core.src.maya.naming_conventions.supamonks.constants import (
    ADDITIONAL_SET_NAME)

# Core - Automonk
from smks_core.src.maya.rigging.automonk.lib import (EXCEPTIONS)
from smks_core.src.maya.rigging.automonk.tools import rename_exception

# Core - Selection
from smks_core.src.maya.rigging.selection_sets import create_set


def create_character_sets(type_suffix, indent=0):
    ind = Indent(indent)

    LOGGER.info('{}Creating character sets...'.format(ind.nt()))
    LOGGER.debug('{}type_suffix: {}'.format(ind.nt(1), type_suffix))
    sides = ('', 'c', 'l', 'r')
    center_body_parts = (
        (
            'head_global',
            (
                'neck', 'head', 'jaw', 'ears', 'tongue', 'teeth', 'eyes',
                'eyelid', 'eyebrow', 'hair',
            )
        ),
        ('torso_global', ('root', 'spine', 'pelvis', 'shoulders'))
    )

    side_body_parts = (
        ('arm_global', ('clavicle', 'arm')),
        ('hand_global', ('hand', 'metacarpal', 'finger')),
        ('leg_global', ('leg',)),
        ('foot_global', ('foot', 'toes')),
    )

    body_parts = []
    for center_body_part, center_sub_parts in center_body_parts:
        sided_sub_parts = []
        for sub_part in center_sub_parts:
            for side in sides:
                sided_sub_parts.append('{}_{}'.format(side, sub_part))
        body_parts.append((center_body_part, sided_sub_parts))
    body_parts.extend(side_body_parts)
    LOGGER.debug('{}body_parts:'.format(ind.nt(1)))
    # pprint.pprint(body_parts)

    every_part = []
    body_sets = []
    registered_items = []
    for body_part, sub_parts in body_parts:
        LOGGER.debug('{}- {}'.format(ind.nt(2), body_part))
        LOGGER.debug("{}Has {} sub-parts.".format(
            ind.nt(3), len(sub_parts)))
        LOGGER.debug('{}sides:'.format(ind.nt(3)))
        for side in sides:
            LOGGER.debug('{}- {}'.format(ind.nt(4), side))

            sided_body_part = body_part
            if side:
                sided_body_part = '{}_{}'.format(side, body_part)
            LOGGER.debug('{}sided_body_part: {}'.format(
                ind.nt(5), sided_body_part))

            sub_sets = []
            for sub_part in sub_parts:
                LOGGER.debug('    - {}'.format(sub_part))
                sided_sub_part = sub_part
                if side:
                    sided_sub_part = '{}_{}'.format(side, sub_part)
                if sided_sub_part in every_part:
                    LOGGER.error(
                        "sided_sub_part '{}' cannot be declared with '{}' "
                        "since it has already been assigned to a previous "
                        "body_part!".format(sided_sub_part, sided_body_part))
                LOGGER.debug(
                    "Adding sided_sub_part '{}' to every_part list...")
                name_pattern = '{}*{}'.format(sided_sub_part, type_suffix)
                set_name = '{}_{}_set'.format(sided_sub_part, type_suffix)
                remove_name_pattern = '{}*_tip_{}'.format(
                    sided_sub_part, type_suffix)
                items = get_items_from_name_pattern(name_pattern)
                if items:
                    every_part.append(sided_sub_part)
                    sub_set = create_set(name_pattern, set_name,
                                         remove_name_pattern)
                    sub_sets.append(sub_set)
                    registered_items.extend(cmds.sets(set_name, q=True))
            if sub_sets:
                body_set_name = f'{sided_body_part}_{type_suffix}_set'
                body_set = create_set(sub_sets, body_set_name)
                body_sets.append(body_set)

    if body_sets:
        # Create full body set
        full_body_set = create_set(body_sets, 'all_{}_set'.format(type_suffix))

        # Add every missing items to the all_anim_set
        all_items = cmds.ls('*{}'.format(type_suffix), sn=True)
        tip_items = cmds.ls('*_tip_{}'.format(type_suffix), sn=True)

        # registered_items = cmds.sets(full_body_set, query=True)
        LOGGER.debug('registered_items:')
        for item in registered_items:
            LOGGER.debug('{}- {}'.format(ind.nt(1), item))

        unwanted_items = registered_items + tip_items
        unregistered_items = [
            item for item in all_items
            if item not in unwanted_items
        ]
        if unregistered_items:
            LOGGER.debug('unregistered_items:')
            for item in unregistered_items:
                LOGGER.debug('{}- {}'.format(ind.nt(1), item))
            cmds.sets(unregistered_items, addElement=full_body_set)

    LOGGER.info('full_body_set: {}'.format(full_body_set))
    return full_body_set


def additional_set(pattern='*_anim', parent_set=ANIMATION_CONTROLLERS_SET):
    """
    Create additional_anim_set
    Args:
        pattern:
        parent_set:

    Returns:

    """
    if not pm.objExists(parent_set):
        raise RuntimeError('Given parent set {} does not exist'.format(
            parent_set))

    valid_type = 'objectSet'
    parent_set_type = cmds.objectType(parent_set)
    if parent_set_type != valid_type:
        raise RuntimeError('Expected a parent set of type {}, got: {}'.format(
            valid_type, parent_set_type))

    items = pm.ls(pattern)
    if not items:
        RuntimeError('Pattern {} does not return anything'.format(items))

    pm.select(items)
    pm.select(parent_set, d=True)

    additional_controllers = []
    for item in pm.ls(sl=True):
        if item.nodeName() in EXCEPTIONS:
            rename_exception(item)
        else:
            additional_controllers.append(item)
    if additional_controllers:
        pm.sets(additional_controllers, n=ADDITIONAL_SET_NAME)
        pm.sets(ANIMATION_CONTROLLERS_SET, addElement=ADDITIONAL_SET_NAME)


def facial_additional_set(
        pattern='facial:*_anim', parent_set='facial:facial_all_anim_set'):
    """
    Create facial:additionnal_anim_set
    Args:
        pattern:
        parent_set:

    Returns:

    """
    additional_set(pattern=pattern, parent_set=parent_set)
