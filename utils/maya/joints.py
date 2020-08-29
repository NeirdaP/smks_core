"""Joints Module."""
import logging
import maya.cmds as mc

# print('{0}SMKS CORE JOINTS{0}'.format('*' * 80))

SPACE = ' ' * 4


def get_radius(item):
    """Return item radius."""
    radius = 1.0  # default radius
    if mc.nodeType(item) == 'joint':
        return mc.getAttr('{}.radius'.format(item))
    else:
        logging.warning(
            "item '{}' is not a joint thus a default radius of 1.0 will be"
            " used.")
    return radius


def get_main_axis_old(item, tolerance=0.001):
    """Get Main Axis (Deprecated)."""
    main_axis = None
    translates = mc.xform(item, query=True, t=True)
    logging.debug('translates: {}'.format(translates))

    main_axis = [0, 0, 0]
    for i in range(len(main_axis)):
        if abs(translates[i]) > tolerance:
            main_axis[i] = translates[i] / abs(translates[i])

    logging.debug('main_axis: {}'.format(main_axis))

    return main_axis


def set_draw_style(items, state_index):
    """Set items' draw style."""
    if state_index not in range(3):
        logging.error(
            'Invalid state_index {} to set draw style'.format(state_index))
        return False
    for item in items:
        mc.setAttr('{}.drawStyle'.format(item), state_index)


def valid_axis(axis):
    """Return True if given axis is valid or False otherwise."""
    x, y, z = axis
    logging.debug('x: {}'.format(x))
    logging.debug('y: {}'.format(y))
    logging.debug('z: {}'.format(z))
    if x and not y and not z:
        return True
    elif not x and y and not z:
        return True
    elif not x and not y and z:
        return True
    else:
        return False


def get_main_axis(items):
    """Get Main Axis."""
    relatives = mc.listRelatives(
        items[1], parent=True, fullPath=True)
    parent_name = None
    if relatives:
        parent_name = relatives[0]
    logging.debug('parent_name: {}'.format(parent_name))

    logging.debug('items[0]: {}'.format(items[0]))
    listed_homonyms = mc.ls(items[0], long=True)
    root_item = ''

    chain_main_axis = [0, 0, 0]
    if listed_homonyms:
        if len(listed_homonyms) > 1:
            message = (
                "More than one listed_homonyms '{}'."
                .format(items[1], listed_homonyms))
            logging.error(message)
            return tuple(chain_main_axis)
        else:
            root_item = listed_homonyms[0]
    logging.debug('root_item: {}'.format(root_item))

    if not parent_name == root_item:
        message = (
            "Second item '{}' is not a child of first item '{}'."
            .format(items[1], root_item))
        logging.error(message)
        return tuple(chain_main_axis)
        # raise RuntimeError(message)

    translates = mc.getAttr('.'.join((items[1], 't')))[0]
    abs_translates = [abs(t) for t in translates]
    logging.debug('abs_translates:')
    max_value = max(abs_translates)
    for i, abs_translate in enumerate(abs_translates):
        logging.debug('    - translate [{}]: {}'.format(i, translates[i]))
        logging.debug('    - abs_translate [{}]: {}'.format(i, abs_translates))
        if abs_translate == max_value:
            chain_main_axis[i] = translates[i] / abs_translate

    logging.debug("chain_main_axis: {}".format(chain_main_axis))
    return tuple(chain_main_axis)


def get_smart_main_axis(main_item, ref_item):
    """Get Smart Main Axis."""
    main_axis = get_main_axis([main_item, ref_item])
    valid_main_axis = valid_axis(main_axis)
    logging.debug('{}valid_main_axis: {}'.format(SPACE, valid_main_axis))
    if not valid_main_axis:
        logging.debug('{}main_item: {}'.format(SPACE * 2, main_item))

        main_duplicate = mc.duplicate(main_item, po=True)[0]
        ref_duplicate = mc.duplicate(ref_item, po=True)[0]
        mc.parent(ref_duplicate, main_duplicate)
        logging.debug('{}main_duplicate: {}'.format(SPACE * 2, main_duplicate))
        logging.debug('{}ref_duplicate: {}'.format(SPACE * 2, ref_duplicate))
        main_axis = get_main_axis([main_duplicate, ref_duplicate])
        logging.debug(
            '{}main_axis (from duplicate): {}'.format(SPACE * 2, main_axis))
        valid_main_axis = valid_axis(main_axis)
        mc.delete(main_duplicate, ref_duplicate)
    logging.debug('{}valid_main_axis: {}'.format(SPACE, valid_main_axis))
    if valid_main_axis:
        return main_axis
    else:
        logging.debug('{}main_axis: {}'.format(SPACE * 2, main_axis))
        msg = (
            "Unable to get any valid main axis from ref_item '{}'."
            .format(ref_item))
        logging.error(msg)
        raise RuntimeError(msg)


def mirror_joint(joint, mirror_plane=(0, 0, 0)):
    """Mirror given joints and rename them appropriately."""
    joints_to_mirror = [joint]
    relatives = mc.listRelatives(joint, ad=True)
    joints_to_mirror.extend(list(reversed(relatives)))
    logging.debug('joints_to_mirror: {}'.format(joints_to_mirror))

    mirrorXY, mirrorXZ, mirrorYZ = mirror_plane
    mirrored_joints = mc.mirrorJoint(
        joint, mirrorXY=mirrorXY, mirrorXZ=mirrorXZ, mirrorYZ=mirrorYZ,
        mirrorBehavior=True)
    logging.debug('mirrored_joints: {}'.format(mirrored_joints))

    joints_to_mirror_length = len(joints_to_mirror)
    mirrored_joints_length = len(mirrored_joints)
    if joints_to_mirror_length != mirrored_joints_length:
        raise IndexError(
            'joints_to_mirror ({}) and mirrored joints ({}) have different '
            'lengths.'.format(joints_to_mirror_length, mirrored_joints_length))

    # Rename mirrored_joints
    logging.debug('Renaming mirrored_joints...')
    renamed_mirrored_joints = []
    replace_table = {'l': 'r', 'r': 'l'}
    for j, joint_name in enumerate(mirrored_joints):
        logging.debug('{}- {}'.format(SPACE, joint_name))
        name_parts = joint_name.split('_')
        for i, name_part in enumerate(name_parts):
            if name_part in replace_table:
                name_parts[i] = replace_table.get(name_part)

        joint_name_last_character = name_part[-1][-1]
        joints_to_mirror_last_character = joints_to_mirror[j][-1]
        logging.debug(
            '{}joint_name_last_character: {}'.format(
                SPACE * 2, joint_name_last_character))
        logging.debug(
            '{}joints_to_mirror_last_character: {}'.format(
                SPACE * 2, joints_to_mirror_last_character))
        if joint_name_last_character.isdigit():
            logging.debug(
                '{}- joint_name_last_character is digit'.format(SPACE * 2))
            if not joints_to_mirror_last_character.isdigit():
                name_parts[i] = name_parts[i][:-1]
            else:
                if joint_name_last_character != \
                        joints_to_mirror_last_character:
                    name_parts[i] = name_parts[i][:-1]

        new_name = '_'.join(name_parts)
        logging.debug('{}new_name: {}'.format(SPACE * 2, new_name))

        # Insert a 'mirrored' name part
        if new_name != joint_name and mc.objExists(new_name):
            name_parts.insert(-1, 'mirrored')
            new_name = '_'.join(name_parts)

        renamed_joint = mc.rename(joint_name, new_name)
        logging.debug('{}renamed_joint: {}'.format(SPACE * 2, renamed_joint))
        renamed_mirrored_joints.append(renamed_joint)

    return renamed_mirrored_joints


def unparent(item):
    """Unparent item and returns his previous parent's name."""
    logging.debug('Unparenting item from its parent...')
    stored_item_parent = mc.listRelatives(item, p=True)
    logging.debug('{}stored_item_parent: {}'.format(SPACE, stored_item_parent))
    mc.parent(item, world=True)
    return stored_item_parent


def orient_joint(
        args, maintainOffset=False,
        aimVector=(1, 0, 0),
        upVector=(0, 1, 0),
        worldUpVector=(0, 1, 0)):
    """
    orient_joint.

    aimConstraint(
        [target...] object ,
        [aimVector=[float, float, float]],
        [layer=string],
        [maintainOffset=boolean],
        [name=string],
        [offset=[float, float, float]],
        [remove=boolean],
        [skip=string],
        [targetList=boolean],
        [upVector=[float, float, float]],
        [weight=float],
        [weightAliasList=boolean],
        [worldUpObject=name],
        [worldUpType=string],
        [worldUpVector=[float, float, float]])
    """
    stored_selection = mc.ls(sl=True)
    mc.select(clear=True)
    mc.undoInfo(openChunk=True)
    try:
        item = None
        aim = None
        up = None
        if args:
            args_amount = len(args)
            item = args[0]
            if args_amount > 1:
                aim = args[1]
                if args_amount > 2:
                    up = args[2]
        else:
            logging.error('args: {}'.format(args))
            RuntimeError('Wrong args were passed.')
        logging.debug('item: {}'.format(item))
        logging.debug('aim: {}'.format(aim))
        logging.debug('up: {}'.format(up))

        if not mc.objExists(item):
            raise RuntimeError('Please provide at least one joint to orient')

        is_joint = False
        if mc.objectType(item) == 'joint':
            is_joint = True

        if args_amount == 1 and is_joint:
            logging.debug('Reorienting single joint...')
            for attr in ('r', 'jo'):
                full_attr = '.'.join([item, attr])
                logging.debug(
                    'setting full_attr {} value to (0, 0, 0) ...'.format(
                        full_attr))
                mc.setAttr(full_attr, 0, 0, 0)
            return True

        if not mc.objExists(aim):
            raise RuntimeError(
                'Please provide at least two items to aim at each other')

        params_dict = {
            'maintainOffset': maintainOffset,
            'aimVector': aimVector,
            'upVector': upVector,
            'worldUpVector': worldUpVector,
        }
        if up:
            if mc.objExists(up):
                params_dict['worldUpType'] = 'object'
                params_dict['worldUpObject'] = up

        relatives_dict = {}
        for maya_obj in (item, aim, up):
            relatives_dict[maya_obj] = mc.listRelatives(maya_obj, ad=True)

        sequences = ((item, aim), (item, up), (aim, item), (up, item))
        parents_dict = {}
        for a, b in sequences:
            if a and relatives_dict[b]:
                if a in relatives_dict[b]:
                    parents_dict[a] = unparent(a)

        for child, parent in parents_dict.iteritems():
            logging.debug(
                'child {} is now unparented and his parent {} has been stored'
                .format(child, parent))

        logging.debug('Creating aimConstraint...')
        logging.debug('params_dict:')
        for key, value in params_dict.iteritems():
            logging.debug('{}- {}: {}'.format(SPACE, key, value))

        logging.debug(
            'mc.aimConstraint({}, {}, **{}'.format(
                aim, item, params_dict))
        # return False
        aim_constraint = mc.aimConstraint(aim, item, **params_dict)
        logging.debug('{}aim_constraint: {}'.format(SPACE, aim_constraint))

        mc.delete(aim_constraint)

        if parents_dict:
            for child, parent in parents_dict.iteritems():
                logging.debug(
                    'Reparenting child {} to its previous parent {}...'.format(
                        child, parent))
                mc.parent(child, parent)

        if is_joint:
            logging.debug("Resetting {}'s rotations...".format(item))
            mc.makeIdentity(item, apply=True, t=False, r=True, s=False)
        mc.select(stored_selection, replace=True)

    finally:
        mc.undoInfo(closeChunk=True)


def get_joints_orient(root_joint):
    joints = mc.listRelatives(root_joint, ad=True, type='joint')
    logging.info('{} items found:'.format(len(joints)))
    skel_dict = {}
    for jnt in joints:
        logging.info('{}- {}'.format(SPACE, jnt))
        jnt_dict = {}
        for channel in ('jo', 'r'):
            jnt_dict[channel] = mc.getAttr('.'.join([jnt, channel]))
        logging.info('{}- {}'.format(SPACE * 2, jnt_dict))
        skel_dict[jnt] = jnt_dict
    return skel_dict


def set_joints_orient(root_joint, skel_dict):
    joints = mc.listRelatives(root_joint, ad=True, type='joint')
    logging.info('{} items found:'.format(len(joints)))
    for jnt in joints:
        logging.info('{}- {}'.format(SPACE, jnt))

        jnt_dict = skel_dict.get(jnt)
        logging.info('{}- {}'.format(SPACE * 2, jnt_dict))
        for channel, value in jnt_dict.iteritems():
            mc.setAttr('.'.join([jnt, channel]), value)
