import logging
import maya.cmds


SPACE = ' ' * 4


def snap_item(item_to_snap, snap_target, on_translates, on_rotates, on_scales):
    translates = maya.cmds.xform(
        snap_target, query=True, worldSpace=True, t=True)
    rotates = maya.cmds.xform(
        snap_target, query=True, worldSpace=True, ro=True)
    scales = maya.cmds.xform(
        snap_target, query=True, worldSpace=True, s=True)

    if on_translates:
        maya.cmds.xform(item_to_snap, worldSpace=True, t=translates)
    if on_rotates:
        maya.cmds.xform(item_to_snap, worldSpace=True, ro=rotates)
    if on_scales:
        maya.cmds.xform(item_to_snap, worldSpace=True, s=scales)


def get_namespace(name):
    namespace_parts = name.split(':')[0:-1]
    short_name = name.split(':')[-1]
    namespace = ''
    if namespace_parts:
        namespace = ':'.join(namespace_parts)
        namespace += ':'
    logging.debug('{}namespace: {}'.format(SPACE, namespace))
    logging.debug('{}short_name: {}'.format(SPACE, short_name))

    return namespace, short_name


def switch_kinematics(switch_anim):
    logging.debug(
        "{}switching kinematics on: '{}'...".format(SPACE, switch_anim))
    if maya.cmds.objExists('{}.ik'.format(switch_anim)) == 0:
        logging.error(
            "item '{}' doesn't have any 'ik' attribute".format(switch_anim))

    switch_anim_namespace, switch_anim_short_name = get_namespace(switch_anim)
    logging.debug(
        '{}switch_anim_namespace: {}'.format(SPACE, switch_anim_namespace))
    logging.debug(
        '{}switch_anim_short_name: {}'.format(SPACE, switch_anim_short_name))

    side = switch_anim_short_name.split('_')[0]
    limb = switch_anim_short_name.split('_')[1]
    limb_increment = ''.join(
        character for character in limb if character.isdigit())

    ik_attr = '{}.ik'.format(switch_anim)
    current_state = maya.cmds.getAttr(ik_attr)

    logging.debug('side: {}'.format(SPACE, side))
    logging.debug('limb: {}'.format(SPACE, limb))
    logging.debug('limb_increment: {}\n'.format(SPACE, limb_increment))

    logging.debug('ik_attr: {}'.format(SPACE, ik_attr))
    logging.debug('current_state: {}'.format(SPACE, current_state))

    translates = 1
    rotates = 1
    scales = 0

    logging.debug("{}Listing items to snap...".format(SPACE))
    items_to_snap = []
    snap_targets = []
    kinematics_mode = ''
    if current_state == 1:
        kinematics_mode = 'Fk'

        # fk to snap
        items_to_snap = maya.cmds.ls(
            '{0}{1}_{2}_?_*fk*anim'.format(switch_anim_namespace, side, limb),
            sn=True)

        # ik snap targets
        snap_targets = maya.cmds.ls(
            '{0}{1}_{2}_?_*ik'.format(switch_anim_namespace, side, limb),
            sn=True)
        if 'leg' in limb:
            logging.debug(
                "{}limb '{}' seems to be a leg!\n".format(SPACE * 3, limb))

            logging.debug(
                '{}Looking for foot_items_to_snap...'.format(SPACE * 3))

            pattern = (
                '{0}{1}_foot{2}*fk*anim'
                .format(switch_anim_namespace, side, limb_increment))
            logging.debug("{}pattern: '{}'".format(SPACE * 3, pattern))

            foot_items_to_snap = maya.cmds.ls(pattern, sn=True)
            logging.debug(
                '{}Foot Items to snap: {}\n'
                .format(SPACE * 3, foot_items_to_snap))

            items_to_snap.extend(foot_items_to_snap)

            logging.debug(
                '{}Looking for foot_snap_targets...'.format(SPACE * 3))

            pattern = (
                '{0}{1}_foot{2}*ik'
                .format(switch_anim_namespace, side, limb_increment))
            logging.debug("{}pattern: '{}'".format(SPACE * 3, pattern))

            foot_snap_targets = maya.cmds.ls(pattern, sn=True)
            logging.debug(
                '{}foot_snap_targets: {}\n'.format(SPACE, foot_snap_targets))

            snap_targets.extend(foot_snap_targets)

            # dg.dPrint(3, debug,  'Looking for toes_items_to_snap...')
            # toes_items_to_snap = maya.cmds.ls('{0}_toes{1}*fk*anim'.format(side, limb_increment), sn=True)
            # dg.dPrint(3, debug,  'Toes Items to snap: {}\n'.format(toes_items_to_snap))

            # items_to_snap.extend(toes_items_to_snap)

            # dg.dPrint(3, debug,  'Looking for toes_snap_targets...')
            # toes_snap_targets = maya.cmds.ls('{0}_toes{1}*ik'.format(side, limb_increment), sn=True)
            # dg.dPrint(3, debug,  'Toes snap targets: {}\n'.format(toes_snap_targets))

            # snap_targets.extend(toes_snap_targets)

        elif 'arm' in limb:
            logging.debug(
                "{}limb '{}' seems to be an arm!\n".format(SPACE * 3, limb))
    else:
        kinematics_mode = 'Ik'

        # ik to snap
        items_to_snap = maya.cmds.ls(
            '{0}{1}_{2}_?_*_ik_anim'.format(switch_anim_namespace, side, limb),
            sn=True)

        # fk snap targets
        snap_targets = maya.cmds.ls(
            '{0}{1}_{2}_?_*_fk_anim'.format(switch_anim_namespace, side, limb),
            sn=True)

        if 'leg' in limb:
            logging.debug(
                '{}Looking for foot_items_to_snap...'.format(SPACE * 3))
            pattern = (
                '{0}{1}_foot{2}_ik_anim'
                .format(switch_anim_namespace, side, limb_increment))
            logging.debug("{}pattern: '{}'".format(SPACE * 3, pattern))

            foot_items_to_snap = maya.cmds.ls(pattern, sn=True)
            logging.debug(
                '{}Foot Items to snap: {}\n'
                .format(SPACE * 3, foot_items_to_snap))

            logging.debug(
                '{}Looking for foot_snap_targets...'.format(SPACE * 3))
            pattern = (
                '{0}{1}_foot{2}_ik_snap'
                .format(switch_anim_namespace, side, limb_increment))

            logging.debug("{}pattern: '{}'".format(SPACE * 3, pattern))
            foot_snap_targets = maya.cmds.ls(pattern, sn=True)

            logging.debug(
                '{}Foot snap targets: {}\n'
                .format(SPACE * 3, foot_snap_targets))

            logging.debug(
                '{}Looking for pv_items_to_snap...'.format(SPACE * 3))
            pattern = (
                '{0}{1}_{2}*ik_pv_anim'
                .format(switch_anim_namespace, side, limb))
            logging.debug("{}pattern: '{}'".format(SPACE * 3, pattern))
            pv_items_to_snap = maya.cmds.ls(pattern, sn=True)
            logging.debug(
                '{}Pv Items to snap: {}\n'.format(SPACE * 3, pv_items_to_snap))

            logging.debug('{}Looking for pv_snap_targets...'.format(SPACE * 3))
            pattern = (
                '{0}{1}_{2}*fk_pv'.format(switch_anim_namespace, side, limb))

            logging.debug("{}pattern: '{}'".format(SPACE * 3, pattern))
            pv_snap_targets = maya.cmds.ls(pattern, sn=True)
            logging.debug(
                '{}Pv snap targets: {}\n'.format(SPACE * 3, pv_snap_targets))

            items_to_snap.extend(foot_items_to_snap)
            items_to_snap.extend(pv_items_to_snap)

            snap_targets.extend(foot_snap_targets)
            snap_targets.extend(pv_snap_targets)

        elif 'arm' in limb:
            logging.debug(
                "{}limb '{}' seems to be an arm!\n".format(SPACE * 3, limb))

    logging.debug('{}Items to snap: {}\n'.format(SPACE, items_to_snap))
    logging.debug('{}Items snap targets: {}\n'.format(SPACE, snap_targets))

    # Checking if IK Foot has custom values that could damage the snap
    logging.debug(
        '{}Checking if IK Foot has custom values that could damage the snap...'
        .format(SPACE))
    ik_foot_attributes = []
    ik_foot_has_values = 0
    sensitive_attributes = [
        'footRoll', 'upDown', 'curl', 'tipToe', 'toesFlex', 'toesBend',
        'toesTwist', 'sides', 'bank', 'leftRight']

    if 'leg' in limb:
        foot_ik_anim = (
            '{}{}_foot{}_ik_anim'
            .format(switch_anim_namespace, side, limb_increment))

        logging.debug(
            "{}Looking for foot_ik_anim '{}' controller..."
            .format(SPACE * 2, foot_ik_anim))
        if maya.cmds.objExists(foot_ik_anim):
            logging.debug(
                "{}Looking for foot custom values that could damage the snap"
                "...".format(SPACE * 3))
            user_attributes = maya.cmds.listAttr(
                foot_ik_anim, ud=True, k=True, u=True, s=True)
            for user_attribute in user_attributes:
                logging.debug(
                    "{}Getting user_attribute '{}' value..."
                    .format(SPACE * 4, user_attribute))

                full_name_attribute = (
                    '{}.{}'.format(foot_ik_anim, user_attribute))

                value = maya.cmds.getAttr(full_name_attribute)
                logging.debug("{}value: '{}'".format(SPACE * 4, value))

                tolerance = 0.0001
                if value < tolerance and value > tolerance * -1:
                    logging.debug(
                        "{}Value '{}' is considered null."
                        .format(SPACE * 5, value))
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

        print message

        reset = 'Reset Values'
        abort = 'Abort Snap'
        ignore = 'Ignore and Snap'
        user_choice = maya.cmds.confirmDialog(
            title='Warning', message=message, button=[reset, abort, ignore],
            defaultButton=abort, cancelButton=abort, dismissString=abort)

        if user_choice == reset:
            print 'Reseting values...'
            for ik_foot_attribute in ik_foot_attributes:
                maya.cmds.setAttr(ik_foot_attribute, 0.0)
        elif user_choice == abort:
            print 'Snap Aborted by user'
            return

    # Snapping items
    for item_to_snap, snap_target in zip(items_to_snap, snap_targets):
        logging.debug(
            "{}Snapping '{}' on '{}'...\n"
            .format(SPACE * 2, item_to_snap, snap_target))

        # rotates = 1

        set_values = 1
        if set_values:
            # if 'foot' in item_to_snap or 'hand' in item_to_snap:
            #     rotates = 0
            snap_item(item_to_snap, snap_target, translates, rotates, scales)

            # Revert ik state (0 -> 1 or 1 -> 0)
            new_state = (1 - current_state)

            logging.debug(
                "{}Setting current_state '{}' to new_state '{}'...\n"
                .format(SPACE * 3, current_state, new_state))
            maya.cmds.setAttr(ik_attr, new_state)
            maya.cmds.setKeyframe(
                ik_attr, itt='stepnext', ott='step', value=new_state)

    message = (
        '[]{0}{1} {2} {3} mode{0}[]'
        .format(SPACE, side, limb, kinematics_mode))
    maya.cmds.headsUpMessage(message)
    logging.debug('{}{}\n'.format(SPACE, message))


def switch_kinematics_on_selected():
    """
    Switch Kinematics on selection
    """
    selection = maya.cmds.ls(sl=True)

    for item in selection:
        item_namespace, item_short_name = get_namespace(item)
        logging.debug('{}item_namespace: {}'.format(SPACE, item_namespace))
        logging.debug('{}item_short_name: {}'.format(SPACE, item_short_name))

        switch_anim = ''
        switch_anims = []

        if maya.cmds.objExists('{}.ik'.format(item)):
            switch_anim = item
        else:
            logging.debug(
                "{}Error: item '{}' doesn't have any 'ik' attribute. Looking "
                "for associated switch_anim...".format(SPACE * 3, item))

            side = item_short_name.split('_')[0]
            limb = item_short_name.split('_')[1]
            limb_increment = ''.join(
                character for character in limb if character.isdigit())
            limb_pure = ''.join([i for i in limb if not i.isdigit()])

            logging.debug('{}side: {}'.format(SPACE, side))
            logging.debug('{}limb: {}'.format(SPACE, limb))
            logging.debug(
                '{}limb_increment: {}\n'.format(SPACE, limb_increment))

            switch_anim_name_template = (
                '{}{}_{}_switch_anim'.format(item_namespace, side, limb))
            alt_limb = ''
            if limb_pure == 'foot':
                alt_limb = 'leg'
            elif limb_pure == 'hand':
                alt_limb = 'arm'
            else:
                logging.debug(
                    "{}Error: No alt_limb could be found...".format(SPACE * 4))

            alt_switch_anim_name_template = (
                '{}{}_{}{}_switch_anim'
                .format(item_namespace, side, alt_limb, limb_increment))
            alt_switch_attr = '{}.ik'.format(alt_switch_anim_name_template)
            if maya.cmds.objExists('{}.ik'.format(switch_anim_name_template)):
                switch_anims = maya.cmds.ls(switch_anim_name_template, sn=True)
            elif maya.cmds.objExists(alt_switch_attr):
                switch_anims = maya.cmds.ls(
                    alt_switch_anim_name_template, sn=True)

        if len(switch_anims) == 1:
            switch_anim = switch_anims[0]

        if maya.cmds.objExists(switch_anim):
            switch_kinematics(switch_anim)
        else:
            logging.debug(
                "{}Error: No switch_anim '{}' could be found..."
                .format(SPACE * 3, item))
