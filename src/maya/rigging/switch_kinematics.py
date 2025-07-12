import pymel.core as pm

from smks_core.src.linguistics.naming_conventions.naming_convention import \
    NamingConvention
from smks_core.src.logging.utils import get_
from smks_core.src.logging.singletons import LOGGER
from smks_core.src.logging.indent import Indent
from smks_core.src.maya.exceptions import RotateOrderMismatchError

from smks_core.src.maya.naming_conventions.constants import (
    DEFAULT_NAMING_CONVENTION)
from smks_core.src.maya.naming_conventions.maya_naming_convention import \
    MayaNamingConvention
from smks_core.src.maya.nodes.attributes.constants import XFORM_ATTRIBUTES
from smks_core.src.maya.nodes.xforms.rotate_orders import check_rotate_order

from smks_core.src.maya.pymel.virtual_instances.get import get_pymel_item
from smks_core.src.maya.rigging.automonk.tools import (check_snap_targets,
                                                       get_snap_target)

from smks_core.src.python.maths.tools import (compare_list_values)
from smks_core.src.python.maths.scalars.utils import is_close


def get_switch_attr(switch_anim, naming_convention=DEFAULT_NAMING_CONVENTION,
                    indent=0):
    """
    Get Switch Attribute PyMel instance, base on given switch_anim and
    Naming Convention
    :param switch_anim: PyMel Transform of an Anim Switch Controller
    :param naming_convention: naming_convention
    :return: Switch Attribute instance
    :rtype: PyMel.nt.Transform
    """
    ind = Indent(indent)
    LOGGER.debug('{}Getting switch_attribute...'.format(ind.nt()))
    switch_attribute_name = naming_convention.get_attr_type_particle(
        'ik_switch')
    full_switch_attribute_name = '{}.{}'.format(
        switch_anim, switch_attribute_name)
    if not pm.objExists(full_switch_attribute_name):
        raise AttributeError(
            "item '{}' does not have any '{}' attribute".format(
                switch_anim, switch_attribute_name))
    LOGGER.debug('{}full_switch_attribute_name: {}'.format(
        ind.nt(1), full_switch_attribute_name))

    switch_attr = pm.PyNode(full_switch_attribute_name)
    LOGGER.debug('{}switch_attr: {} ({})'.format(
        ind.nt(1), switch_attr, type(switch_attr)))
    return switch_attr


def get_namespace(switch_anim, indent=0):
    """
    Get given item's Namespace
    :param switch_anim: PyMel Transform of an Anim Switch Controller
    :return: namespace
    :rtype: str
    """
    ind = Indent(indent)
    namespace = switch_anim.namespace()
    LOGGER.debug('{}namespace: {}'.format(ind.nt(), namespace))
    return namespace


def get_side(switch_anim, naming_convention=DEFAULT_NAMING_CONVENTION,
             indent=0):
    """
    Get Side based on given Switch Anim controller name and Naming Convention
    :param switch_anim: PyMel Transform of an Anim Switch Controller
    :param naming_convention: naming_convention
    :return: side name particle
    :rtype: str
    """
    ind = Indent(indent)
    normalized_side = naming_convention.get_side_from_name(
        switch_anim.nodeName(stripNamespace=True))
    side = naming_convention.get_side_particle(normalized_side)
    LOGGER.debug('{}side: {}'.format(ind.nt(), side))
    return side


def get_limb(
        switch_anim, naming_convention=DEFAULT_NAMING_CONVENTION,
        # exceptions=['switch',],
        indent=0):
    ind = Indent(indent)
    core_name = naming_convention.get_core_name(
        switch_anim.shortName(stripNamespace=True))
    # limbs = '_'.join(_ for _ in core_name.split('_') if _ not in exceptions)
    limb = core_name.split('_')[0]
    LOGGER.debug('{}limb: {}'.format(ind.nt(), limb))
    return limb


def get_basename(namespace, side, limb, limb_increment, indent=0):
    ind = Indent(indent)
    LOGGER.debug('{}namespace: {}'.format(ind.nt(1), namespace))
    LOGGER.debug('{}side: {}'.format(ind.nt(1), side))
    LOGGER.debug('{}limb: {}'.format(ind.nt(1), limb))
    LOGGER.debug('{}limb_increment: {}'.format(ind.nt(1), limb_increment))
    return '{}{}_{}{}'.format(namespace, side, limb, limb_increment)


def get_pattern_items(pattern, label='items', indent=0):
    ind = Indent(indent)
    LOGGER.debug('{}pattern: {}'.format(ind.nt(), pattern))
    items = pm.ls(pattern)
    LOGGER.debug('{}Found {} {}:'.format(ind.nt(1), len(items), label))
    for item in items:
        LOGGER.debug('{}- {}'.format(ind.nt(2), item))
    if not items:
        raise NameError('No {} seem to match the pattern {}'.format(
            label, pattern))
    return items


def display_message(side, limb, limb_increment, kinematics_mode, indent=0):
    ind = Indent(indent)
    message = ('{} {}{} switched to {} mode'.format(
        side, limb, limb_increment, kinematics_mode))
    pm.headsUpMessage(message)


def snap_item(item_to_snap, snap_target):
    LOGGER.info(f'Snapping {item_to_snap} > {snap_target}...')

    assert item_to_snap, f'Expected an item_to_snap, got: {item_to_snap}.'

    assert snap_target, f'Expected a snap_target, got: {snap_target}.'

    try:
        check_rotate_order(item_to_snap, snap_target)
    except RotateOrderMismatchError as e:
        LOGGER.warning(str(e))
    target_matrix = pm.xform(snap_target, q=True, ws=True, matrix=True)

    # target_pos = pm.xform(snap_target, q=True, ws=True, t=True)
    # target_rot = pm.xform(snap_target, q=True, ws=True, ro=True)
    target_scale = pm.xform(snap_target, q=True, os=True, s=True)

    pm.xform(item_to_snap, ws=True, matrix=target_matrix)

    # pm.xform(item_to_snap, ws=True, t=target_pos)
    # pm.xform(item_to_snap, ws=True, ro=target_rot)
    pm.xform(item_to_snap, os=True, s=target_scale)  # override scale object sp

    item_matrix = pm.xform(item_to_snap, q=True, ws=True, matrix=True)
    print('matrices (target, item):')
    # print(target_matrix)
    print(item_matrix)

    # tmp checks
    print(compare_list_values(target_matrix, item_matrix))

    current_time = pm.currentTime()
    for attr in XFORM_ATTRIBUTES:
        full_attr = pm.PyNode(f'{item_to_snap}.{attr}')
        value = full_attr.get()
        pm.setKeyframe(full_attr, time=(current_time, current_time), v=value)

def snap_ik_tip(item_to_snap, snap_target):
    LOGGER.info(f'Snapping {item_to_snap} > {snap_target}...')
    assert item_to_snap, f'Expected an item_to_snap, got: {item_to_snap}.'
    assert snap_target, f'Expected a snap_target, got: {snap_target}.'
    target_matrix = pm.xform(snap_target, q=True, ws=True, matrix=True)

    target_pos = pm.xform(snap_target, q=True, ws=True, t=True)
    target_rot = pm.xform(snap_target, q=True, ws=True, ro=True)
    target_scale = pm.xform(snap_target, q=True, os=True, s=True)

    pm.xform(item_to_snap, ws=True, t=target_pos)
    pm.xform(item_to_snap, ws=True, ro=target_rot)
    pm.xform(item_to_snap, os=True, s=target_scale)

    # tmp check
    item_pos = pm.xform(item_to_snap, q=True, ws=True, t=True)
    item_rot = pm.xform(item_to_snap, q=True, ws=True, ro=True)
    item_scale = pm.xform(item_to_snap, q=True, os=True, s=True)

    LOGGER.info(f'target_pos == item_pos: '
                f'{compare_list_values(target_pos, item_pos)}')
    LOGGER.info(f'target_rot == item_rot: '
                f'{compare_list_values(target_rot, item_rot)}')
    LOGGER.info(f'target_scale == item_scale: '
                f'{compare_list_values(target_scale, item_scale)}')

    current_time = pm.currentTime()
    for attr in XFORM_ATTRIBUTES:
        full_attr = pm.PyNode(f'{item_to_snap}.{attr}')
        value = full_attr.get()
        pm.setKeyframe(full_attr, time=(current_time, current_time), v=value)


def set_value(switch_attr, indent=0):
    ind = Indent(indent)
    LOGGER.info('Setting Value on {}'.format(switch_attr))
    current_state = switch_attr.get()
    LOGGER.info('{}current_state: {}'.format(ind.nt(1), current_state))

    # Revert ik state (0 -> 1 or 1 -> 0)
    new_state = (1 - current_state)
    LOGGER.info('{}new_state: {}'.format(ind.nt(1), new_state))

    LOGGER.info(
        "{}Switching from current_state '{}' to new_state '{}'..."
        .format(ind.nt(3), current_state, new_state))
    # pm.setAttr(ik_attr, new_state)
    switch_attr.set(new_state)

    LOGGER.info(
        '{}Setting Animation Keyframe on Switch Attribute...'.format(
            ind.nt(3)))
    pm.setKeyframe(
        switch_attr, itt='stepnext', ott='step', value=new_state)
    if not switch_attr.get() == new_state:
        raise ValueError('Unable to set {} to new value: {}'.format(
            switch_attr, new_state))


def get_fk_items_to_snap(namespace: str, side: str, limb: str,
                         limb_increment: int, indent: int=0):
    """
    Args:
        namespace: character_namespace
        side: limbs side
        limb: limbs name
        limb_increment: limbs increment if several occurrences exist
        indent: for logging only

    Returns:
        items to snap from namespace, side, limbs and lim_increment base on
        name.
    """
    ind = Indent(indent)

    basename = get_basename(namespace, side, limb, limb_increment)

    # fk to snap
    items_to_snap = get_pattern_items(f'{basename}_?_*fk*anim',
                                      label='items_to_snap', indent=2)

    if 'leg' in limb:
        LOGGER.debug(
            "{}limb '{}' seems to be a leg!\n".format(ind.nt(3), limb))

        foot_basename = '{}{}_foot{}'.format(namespace, side, limb_increment)

        items_to_snap.extend(
            get_pattern_items(
                '{}*fk*anim'.format(foot_basename),
                label='foot_items_to_snap', indent=5))

    elif 'arm' in limb:
        LOGGER.debug(
            "{}limb '{}' seems to be an arm!\n".format(ind.nt(3), limb))
        hand_basename = '{}{}_hand{}'.format(namespace, side, limb_increment)

        items_to_snap.extend(
            get_pattern_items(
                '{}*fk*anim'.format(hand_basename),
                label='hand_items_to_snap', indent=5))
    else:
        raise NameError(
            'Expected a limbs nammed "Arm" or "Leg", got "{}"'.format(limb))
    return items_to_snap


def get_ik_items_to_snap(namespace, side, limb, limb_increment, indent=0):
    ind = Indent(indent)

    basename = get_basename(namespace, side, limb, limb_increment)
    if 'leg' in limb:
        LOGGER.debug(
            '{}Looking for foot_items_to_snap...'.format(ind.nt(3)))
        items_to_snap = get_pattern_items(
            '{}{}_foot{}_ik_anim'.format(namespace, side, limb_increment),
            label='foot_items_to_snap', indent=2)

    elif 'arm' in limb:
        LOGGER.debug(
            "{}limb '{}' seems to be an arm!\n".format(ind.nt(3), limb))
        LOGGER.debug(
            '{}Looking for hand_items_to_snap...'.format(ind.nt(3)))
        items_to_snap = get_pattern_items(
            '{}{}_hand{}_ik_anim'.format(namespace, side, limb_increment),
            label='hand_items_to_snap', indent=2)
    else:
        raise NameError(
            'Expected a limbs nammed "arm" or "leg", got "{}"'.format(limb))

    pv_items_to_snap = get_pattern_items(
        '{}*ik_pv_anim'.format(basename), label='pv_items_to_snap', indent=2)
    items_to_snap.extend(pv_items_to_snap)

    return items_to_snap


def get_limb_parts(switch_anim, indent=0):
    ind = Indent(indent)
    switch_attr = get_switch_attr(switch_anim, indent=indent)
    namespace = get_namespace(switch_anim, indent=indent)
    side = get_side(switch_anim, indent=indent)
    limb = get_limb(switch_anim, indent=indent)

    limb_increment = ''.join(_ for _ in limb if _.isdigit())
    LOGGER.debug('limb_increment: {}\n'.format(ind.nt(), limb_increment))
    return switch_attr, namespace, side, limb, limb_increment


def get_items_to_snap(
        switch_attr, namespace, side, limb, limb_increment, indent=0):
    ind = Indent(indent)

    current_state = switch_attr.get()
    LOGGER.debug('current_state: {}'.format(ind.nt(1), current_state))

    LOGGER.debug("{}Listing items to snap...".format(ind.nt(1)))
    if current_state == 1:
        # Limb is currently in IK Mode, Snapping FK to IK before Switch
        kinematics_mode = 'Fk'
        items_to_snap = get_fk_items_to_snap(
            namespace, side, limb, limb_increment)
    else:
        # Limb is currently in FK Mode, Snapping IK to FK before Switch
        kinematics_mode = 'Ik'
        items_to_snap = get_ik_items_to_snap(
            namespace, side, limb, limb_increment)
    LOGGER.debug('{}items_to_snap ({}): {}'.format(
        ind.nt(1), len(items_to_snap), items_to_snap))
    LOGGER.debug('{}kinematics_mode: {}'.format(ind.nt(1), kinematics_mode))

    try:
        check_snap_targets(items_to_snap)
    except Exception as e:
        ok = 'Ok'
        pm.confirmDialog(
            title='Error',
            message='{}\nPlease refer to the Rigging Department.'.format(
                str(e)),
            button=[ok, ],
            defaultButton=ok)
        raise e

    return items_to_snap, kinematics_mode


def check_foot_attributes(
        namespace, side, limb_increment, limb='foot',
        naming_convention: MayaNamingConvention=DEFAULT_NAMING_CONVENTION,
        indent=0):
    ind = Indent(indent)
    foot_ik_anim = ('{}{}_{}{}_ik_anim'.format(
        namespace, side, limb, limb_increment))

    LOGGER.debug(
        "{}Looking for foot_ik_anim '{}' controller..."
        .format(ind.nt(2), foot_ik_anim))

    # Checking if IK Foot has custom values that could damage the snap
    LOGGER.debug(
        '{}Checking if IK {} has custom values that could damage the '
        'snap...'.format(ind.nt(1), limb))
    ik_foot_attributes = []
    if pm.objExists(foot_ik_anim):
        LOGGER.debug(
            "{}Looking for {} custom values that could damage the snap"
            "...".format(ind.nt(3), limb))
        user_attributes = pm.listAttr(
            foot_ik_anim, ud=True, k=True, u=True, s=True)
        for user_attribute in user_attributes:
            LOGGER.debug(
                "{}Getting user_attribute '{}' value..."
                .format(ind.nt(4), user_attribute))

            full_name_attribute = (
                '{}.{}'.format(foot_ik_anim, user_attribute))

            value = pm.getAttr(full_name_attribute)
            LOGGER.debug("{}value: '{}'".format(ind.nt(4), value))

            if is_close(value, 0, abs_tol=0.0001):
                LOGGER.debug("{}Value '{}' is considered null.".format(
                    ind.nt(5), value))
            else:
                if user_attribute in naming_convention.get_rf_attributes():
                    ik_foot_attributes.append(full_name_attribute)

    if ik_foot_attributes:
        message = "Some values have been detected on following attributes:"

        for ik_foot_attr in ik_foot_attributes:
            message += '\n    - {}'.format(ik_foot_attr)

        message += (
            '\n\nYou should reset them before performing ik/fk snap to '
            'avoid unpredictible results.\nDo you want to reset them now?')

        print(message)

        reset = 'Reset Values'
        abort = 'Abort Snap'
        ignore = 'Ignore and Snap'
        user_choice = pm.confirmDialog(
            title='Warning', message=message,
            button=[reset, abort, ignore],
            defaultButton=abort, cancelButton=abort, dismissString=abort)

        if user_choice == reset:
            print('Reseting values...')
            for ik_foot_attribute in ik_foot_attributes:
                pm.setAttr(ik_foot_attribute, 0.0)
        elif user_choice == abort:
            raise RuntimeError('Snap Aborted by user')


def snap_items(items_to_snap, switch_attr, set_values=1):
    """
    Snap each item in the items_to_snap list with their declared snap_target
    """
    LOGGER.debug(f'{get_(0)}Snapping {len(items_to_snap)} items...')
    for item_to_snap in items_to_snap:
        snap_target = get_snap_target(item_to_snap)
        LOGGER.debug(f'{get_(1)}- {item_to_snap} -> {snap_target}')
        if set_values:
            snap_item(item_to_snap, snap_target)
    set_value(switch_attr)
    LOGGER.debug(f'{get_(1)}switch_attr.get(): {switch_attr.get()}')


def switch_kinematics(switch_anim,
                      naming_convention=DEFAULT_NAMING_CONVENTION):
    """
    Switch Given Switch Anim Controller Kinematics state
    :param switch_anim: PyMel Transform of an Anim Switch Controller
    :param naming_convention: naming_convention
    """
    import logging
    LOGGER.setLevel(logging.DEBUG)

    # Get Switch item
    switch_anim = get_pymel_item(switch_anim)
    LOGGER.debug(f"{get_(0)}switching kinematics on: '{switch_anim}'...")

    # Get Switch attribute, namespace, side, limbs and limb_increment
    switch_attr, namespace, side, limb, limb_increment = get_limb_parts(
        switch_anim, indent=2)

    # Get items to snap and kinematics_mode
    items_to_snap, kinematics_mode = get_items_to_snap(
        switch_attr, namespace, side, limb, limb_increment, indent=2)

    # if limbs is a leg, check reverse foot attributes
    if 'leg' in limb:
        check_foot_attributes(
            namespace, side, limb_increment,
            naming_convention=naming_convention, indent=1)

    # snap each item in items_to_snap to their snap_target
    snap_items(items_to_snap, switch_attr)

    # display message at the end
    display_message(side, limb, limb_increment, kinematics_mode)


def get_switch_anim(item, indent=0):
    ind = Indent(indent)

    namespace = get_namespace(item)

    if pm.objExists('{}.ik'.format(item)):
        switch_anim = get_pymel_item(item)
    else:
        LOGGER.warning(
            "{}item '{}' doesn't have any 'ik' attribute. Looking "
            "for associated switch_anim...".format(ind.nt(3), item))

        # side = item_short_name.split('_')[0]
        side = get_side(item)
        # limbs = item_short_name.split('_')[1]
        limb = get_limb(item)

        limb_increment = ''.join(
            character for character in limb if character.isdigit())
        limb_pure = ''.join([i for i in limb if not i.isdigit()])

        # LOGGER.debug('{}side: {}'.format(ind.nt(1), side))
        # LOGGER.debug('{}limbs: {}'.format(ind.nt(1), limbs))
        LOGGER.debug(
            '{}limb_increment: {}\n'.format(ind.nt(1), limb_increment))

        basename = get_basename(namespace, side, limb, limb_increment)

        switch_anim_name_template = ('{}_switch_anim'.format(basename))
        alt_limb = ''
        if limb_pure == 'foot':
            alt_limb = 'leg'
        elif limb_pure == 'hand':
            alt_limb = 'arm'
        else:
            LOGGER.debug(
                "{}Error: No alt_limb could be found...".format(ind.nt(4)))
        LOGGER.info('alt_limb: {}'.format(alt_limb))

        alt_switch_anim_name_template = '{}_switch_anim'.format(basename)
        alt_switch_attr = '{}.ik'.format(alt_switch_anim_name_template)

        switch_anims = []
        if pm.objExists('{}.ik'.format(switch_anim_name_template)):
            switch_anims = pm.ls(switch_anim_name_template, sn=True)
        elif pm.objExists(alt_switch_attr):
            switch_anims = pm.ls(
                alt_switch_anim_name_template, sn=True)

        if not switch_anims:
            raise NameError(
                'No switch_anim could be identified from "{}"'.format(
                    basename))
        if len(switch_anims) > 1:
            raise NameError(
                'Mode than 1 switch_anim ({}) has been identified: {}'.format(
                    len(switch_anims), switch_anims))
        switch_anim = switch_anims[0]

    return switch_anim


def switch_kinematics_on_selected(indent=0):
    """
    Switch Kinematics on selection
    """
    ind = Indent(indent)
    selection = pm.ls(sl=True)

    for item in selection:
        LOGGER.debug('{}- {}'.format(ind.nt(1), item))
        switch_anim = get_switch_anim(item, indent=2)
        switch_kinematics(switch_anim, indent=2)
