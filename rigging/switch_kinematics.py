from smks_core.logging import LOGGER, Indent
from smks_core.utils.maya import pymel_tools
from smks_core.naming_conventions import DEFAULT_NAMING_CONVENTION
from smks_core.rigging.automonk import tools
import pymel.core as pm


def get_switch_attr(
        switch_anim, naming_convention=DEFAULT_NAMING_CONVENTION, indent=0):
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

    switch_attr = pm.Attribute(full_switch_attribute_name)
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


def get_side(
        switch_anim, naming_convention=DEFAULT_NAMING_CONVENTION, indent=0):
    """
    Get Side based on given Switch Anim controller name and Naming Convention
    :param switch_anim: PyMel Transform of an Anim Switch Controller
    :param naming_convention: naming_convention
    :return: side name particle
    :rtype: str
    """
    ind = Indent(indent)
    normalized_side = naming_convention.get_side(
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
    # limb = '_'.join(_ for _ in core_name.split('_') if _ not in exceptions)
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
    LOGGER.debug('{}{}\n'.format(ind.nt(1), message))


def snap_item(item_to_snap, snap_target):
    pm.xform(item_to_snap, ws=True, matrix=pm.xform(
        snap_target, q=True, ws=True, matrix=True))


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


def snap_fk_to_ik(namespace, side, limb, limb_increment, indent=0):
    ind = Indent(indent)

    basename = get_basename(namespace, side, limb, limb_increment)

    # fk to snap
    items_to_snap = get_pattern_items(
        '{}_?_*fk*anim'.format(basename), label='items_to_snap', indent=2)

    if 'leg' in limb:
        LOGGER.debug(
            "{}limb '{}' seems to be a leg!\n".format(ind.nt(3), limb))

        foot_basename = '{}{}_foot{}'.format(
            namespace, side, limb_increment)

        items_to_snap.extend(
            get_pattern_items(
                '{}*fk*anim'.format(foot_basename),
                label='foot_items_to_snap', indent=5))

    elif 'arm' in limb:
        LOGGER.debug(
            "{}limb '{}' seems to be an arm!\n".format(ind.nt(3), limb))
    else:
        raise NameError(
            'Expected a limb nammed "Arm" or "Leg", got "{}"'.format(limb))
    return items_to_snap


def snap_ik_to_fk(namespace, side, limb, limb_increment, indent=0):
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
            'Expected a limb nammed "arm" or "leg", got "{}"'.format(limb))

    pv_items_to_snap = get_pattern_items(
        '{}*ik_pv_anim'.format(basename), label='pv_items_to_snap', indent=2)
    items_to_snap.extend(pv_items_to_snap)

    return items_to_snap


def switch_kinematics(
        switch_anim, naming_convention=DEFAULT_NAMING_CONVENTION, indent=0):
    """
    Switch Given Switch Anim Controller Kinematics state
    :param switch_anim: PyMel Transform of an Anim Switch Controller
    :param naming_convention: naming_convention
    """
    import logging
    LOGGER.setLevel(logging.DEBUG)

    ind = Indent(indent)

    LOGGER.debug("{}switching kinematics on: '{}'...".format(
        ind.nt(), switch_anim))

    switch_anim = pymel_tools.get_pymel_item(switch_anim)

    switch_attr = get_switch_attr(switch_anim, indent=2)
    namespace = get_namespace(switch_anim, indent=2)
    side = get_side(switch_anim, indent=2)
    limb = get_limb(switch_anim, indent=2)

    limb_increment = ''.join(_ for _ in limb if _.isdigit())
    LOGGER.debug('limb_increment: {}\n'.format(ind.nt(1), limb_increment))

    current_state = switch_attr.get()
    LOGGER.debug('current_state: {}'.format(ind.nt(1), current_state))

    LOGGER.debug("{}Listing items to snap...".format(ind.nt(1)))

    if current_state == 1:
        # Limb is currently in IK Mode, Snapping FK to IK before Switch
        kinematics_mode = 'Fk'
        items_to_snap = snap_fk_to_ik(namespace, side, limb, limb_increment)
    else:
        # Limb is currently in FK Mode, Snapping IK to FK before Switch
        kinematics_mode = 'Ik'
        items_to_snap = snap_ik_to_fk(namespace, side, limb, limb_increment)
    LOGGER.debug('{}items_to_snap ({}): {}'.format(
        ind.nt(1), len(items_to_snap), items_to_snap))

    # Checking if IK Foot has custom values that could damage the snap
    LOGGER.debug(
        '{}Checking if IK Foot has custom values that could damage the snap...'
        .format(ind.nt(1)))
    ik_foot_attributes = []
    ik_foot_has_values = 0
    sensitive_attributes = [
        'footRoll', 'upDown', 'curl', 'tipToe', 'toesFlex', 'toesBend',
        'toesTwist', 'sides', 'bank', 'leftRight']

    if 'leg' in limb:
        foot_ik_anim = (
            '{}{}_foot{}_ik_anim'
            .format(namespace, side, limb_increment))

        LOGGER.debug(
            "{}Looking for foot_ik_anim '{}' controller..."
            .format(ind.nt(2), foot_ik_anim))
        if pm.objExists(foot_ik_anim):
            LOGGER.debug(
                "{}Looking for foot custom values that could damage the snap"
                "...".format(ind.nt(3)))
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

                tolerance = 0.0001
                if value < tolerance and value > tolerance * -1:
                    LOGGER.debug(
                        "{}Value '{}' is considered null."
                        .format(ind.nt(5), value))
                else:
                    if user_attribute in sensitive_attributes:
                        ik_foot_attributes.append(full_name_attribute)
                        ik_foot_has_values = 1

    if ik_foot_has_values == 1:
        message = "Some values have been detected on following attributes:"

        for ik_foot_attr in ik_foot_attributes:
            message += '\n    - {}'.format(ik_foot_attr)

        message += (
            '\n\nYou should reset them before performing ik/fk snap to avoid'
            ' unpredictible results.\nDo you want to reset them now?')

        print(message)

        reset = 'Reset Values'
        abort = 'Abort Snap'
        ignore = 'Ignore and Snap'
        user_choice = pm.confirmDialog(
            title='Warning', message=message, button=[reset, abort, ignore],
            defaultButton=abort, cancelButton=abort, dismissString=abort)

        if user_choice == reset:
            print('Reseting values...')
            for ik_foot_attribute in ik_foot_attributes:
                pm.setAttr(ik_foot_attribute, 0.0)
        elif user_choice == abort:
            raise RuntimeError('Snap Aborted by user')

    # Snapping items
    set_values = 1
    if items_to_snap:
        for item_to_snap in items_to_snap:
            snap_target = tools.get_snap_target(item_to_snap)
            if set_values:
                LOGGER.debug(
                    "{}Snapping item '{}' from snap_target '{}'...".format(
                        ind.nt(2), item_to_snap, snap_target))
                snap_item(item_to_snap, snap_target)
        set_value(switch_attr)

    LOGGER.info('{}switch_attr.get(): {}'.format(ind.nt(1), switch_attr.get()))
    display_message(side, limb, limb_increment, kinematics_mode)

    LOGGER.setLevel(logging.INFO)


def get_switch_anim(item, indent=0):
    ind = Indent(indent)

    namespace = get_namespace(item)

    if pm.objExists('{}.ik'.format(item)):
        switch_anim = pymel_tools.get_pymel_item(item)
    else:
        LOGGER.warning(
            "{}item '{}' doesn't have any 'ik' attribute. Looking "
            "for associated switch_anim...".format(ind.nt(3), item))

        # side = item_short_name.split('_')[0]
        side = get_side(item)
        # limb = item_short_name.split('_')[1]
        limb = get_limb(item)

        limb_increment = ''.join(
            character for character in limb if character.isdigit())
        limb_pure = ''.join([i for i in limb if not i.isdigit()])

        # LOGGER.debug('{}side: {}'.format(ind.nt(1), side))
        # LOGGER.debug('{}limb: {}'.format(ind.nt(1), limb))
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
