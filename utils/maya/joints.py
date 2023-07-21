"""Joints Module."""
from smks_core.logging import LOGGER, SPACE
# import maya.cmds as mc
import pymel.core as pm


LIMB_TYPE_LABELS = (
        None,
        'Root',
        'Hip',
        'Knee',
        'Foot',
        'Toe',
        'Spine',
        'Neck',
        'Head',
        'Collar',
        'Shoulder',
        'Elbow',
        'Hand',
        'Finger',
        'Thumb',
        'PropA',
        'PropB',
        'PropC',
        'Other',
        'Index Finger',
        'Middle Finger',
        'Ring Finger',
        'Pinky Finger',
        'Extra Finger',
        'Big Toe',
        'Index Toe',
        'Middle Toe',
        'Ring Toe',
        'Pinky Toe',
        'Foot Thumb',
        # 'Extra Toe',
        # 'Other Type'
    )


def get_radius(item):
    """Return item radius."""
    radius = 1.0  # default radius
    if pm.nodeType(item) == 'joint':
        return pm.getAttr('{}.radius'.format(item))
    else:
        LOGGER.warning(
            "item '{}' is not a joint thus a default radius of 1.0 will be"
            " used.")
    return radius


def get_joint_radius(joint):
    return joint.radius.get()


def get_main_axis_old(item, tolerance=0.001):
    """Get Main Axis (Deprecated)."""
    main_axis = None
    translates = pm.xform(item, query=True, t=True)
    LOGGER.debug('translates: {}'.format(translates))

    main_axis = [0, 0, 0]
    for i in range(len(main_axis)):
        if abs(translates[i]) > tolerance:
            main_axis[i] = translates[i] / abs(translates[i])

    LOGGER.debug('main_axis: {}'.format(main_axis))

    return main_axis


def set_draw_style(items, state_index):
    """Set items' draw style."""
    if state_index not in list(range(3)):
        LOGGER.error(
            'Invalid state_index {} to set draw style'.format(state_index))
        return False
    for item in items:
        pm.setAttr('{}.drawStyle'.format(item), state_index)


def valid_axis(axis):
    """Return True if given axis is valid or False otherwise."""
    x, y, z = axis
    LOGGER.debug('x: {}'.format(x))
    LOGGER.debug('y: {}'.format(y))
    LOGGER.debug('z: {}'.format(z))
    if x and not y and not z:
        return True
    elif not x and y and not z:
        return True
    elif not x and not y and z:
        return True
    else:
        return False


def get_main_axis(item, child):
    """Get Main Axis."""
    relatives = pm.listRelatives(child, parent=True, fullPath=True)
    child_parent = None
    if relatives:
        child_parent = relatives[0]
    LOGGER.debug('child_parent: {}'.format(child_parent))

    LOGGER.debug('item: {}'.format(item))
    listed_homonyms = pm.ls(item, int=True)

    chain_main_axis = [0, 0, 0]
    if listed_homonyms:
        if len(listed_homonyms) > 1:
            raise RuntimeError(
                "More than one item is nammed like child '{}'.".format(
                    child, listed_homonyms))
        else:
            item = listed_homonyms[0]
    LOGGER.debug('item: {}'.format(item))

    if child_parent != item:
        raise RuntimeError(
            "child_item '{}' is not an actual child of item '{}'.".format(
                child, item))
        # raise RuntimeError(message)

    # translates = pm.getAttr('.'.join((str(child), 't')))[0]
    translates = child.translate.get()
    abs_translates = [abs(t) for t in translates]
    LOGGER.debug('abs_translates:')
    max_value = max(abs_translates)
    for i, abs_translate in enumerate(abs_translates):
        LOGGER.debug('{}- translate [{}]: {}'.format(SPACE, i, translates[i]))
        LOGGER.debug('{}- abs_translate [{}]: {}'.format(
            SPACE, i, abs_translates))
        if abs_translate == max_value:
            if not abs_translate:
                raise RuntimeError('Max translate for item {} is: {}'.format(
                    abs_translate))
            chain_main_axis[i] = translates[i] / abs_translate

    LOGGER.debug("chain_main_axis: {}".format(chain_main_axis))
    return tuple(chain_main_axis)


def get_smart_main_axis(main_item, ref_item):
    """Get Smart Main Axis."""
    main_axis = get_main_axis(main_item, ref_item)
    valid_main_axis = valid_axis(main_axis)
    LOGGER.debug('{}valid_main_axis: {}'.format(SPACE, valid_main_axis))
    if not valid_main_axis:
        LOGGER.debug('{}main_item: {}'.format(SPACE * 2, main_item))

        main_duplicate = pm.duplicate(main_item, po=True)[0]
        ref_duplicate = pm.duplicate(ref_item, po=True)[0]
        pm.parent(ref_duplicate, main_duplicate)
        LOGGER.debug('{}main_duplicate: {}'.format(SPACE * 2, main_duplicate))
        LOGGER.debug('{}ref_duplicate: {}'.format(SPACE * 2, ref_duplicate))
        main_axis = get_main_axis(main_duplicate, ref_duplicate)
        LOGGER.debug(
            '{}main_axis (from duplicate): {}'.format(SPACE * 2, main_axis))
        valid_main_axis = valid_axis(main_axis)
        pm.delete(main_duplicate, ref_duplicate)
    LOGGER.debug('{}valid_main_axis: {}'.format(SPACE, valid_main_axis))
    if valid_main_axis:
        return main_axis
    else:
        LOGGER.debug('{}main_axis: {}'.format(SPACE * 2, main_axis))
        msg = (
            "Unable to get any valid main axis from ref_item '{}'."
            .format(ref_item))
        LOGGER.error(msg)
        raise RuntimeError(msg)


def mirror_joint(joint, mirror_plane=(0, 0, 0)):
    """Mirror given joints and rename them appropriately."""
    joints_to_mirror = [joint]
    relatives = pm.listRelatives(joint, ad=True)
    joints_to_mirror.extend(list(reversed(relatives)))
    LOGGER.debug('joints_to_mirror: {}'.format(joints_to_mirror))

    mirrorXY, mirrorXZ, mirrorYZ = mirror_plane
    mirrored_joints = pm.mirrorJoint(
        joint, mirrorXY=mirrorXY, mirrorXZ=mirrorXZ, mirrorYZ=mirrorYZ,
        mirrorBehavior=True)
    LOGGER.debug('mirrored_joints: {}'.format(mirrored_joints))

    joints_to_mirror_length = len(joints_to_mirror)
    mirrored_joints_length = len(mirrored_joints)
    if joints_to_mirror_length != mirrored_joints_length:
        raise IndexError(
            'joints_to_mirror ({}) and mirrored joints ({}) have different '
            'lengths.'.format(joints_to_mirror_length, mirrored_joints_length))

    # Rename mirrored_joints
    LOGGER.debug('Renaming mirrored_joints...')
    renamed_mirrored_joints = []
    replace_table = {'l': 'r', 'r': 'l'}
    for j, joint_name in enumerate(mirrored_joints):
        LOGGER.debug('{}- {}'.format(SPACE, joint_name))
        name_parts = str(joint_name).split('_')
        for i, name_part in enumerate(name_parts):
            if name_part in replace_table:
                name_parts[i] = replace_table.get(name_part)

        joint_name_last_character = name_part[-1][-1]
        joints_to_mirror_last_character = str(joints_to_mirror[j])[-1]
        LOGGER.debug(
            '{}joint_name_last_character: {}'.format(
                SPACE * 2, joint_name_last_character))
        LOGGER.debug(
            '{}joints_to_mirror_last_character: {}'.format(
                SPACE * 2, joints_to_mirror_last_character))
        if joint_name_last_character.isdigit():
            LOGGER.debug(
                '{}- joint_name_last_character is digit'.format(SPACE * 2))
            if not joints_to_mirror_last_character.isdigit():
                name_parts[i] = name_parts[i][:-1]
            else:
                if joint_name_last_character != \
                        joints_to_mirror_last_character:
                    name_parts[i] = name_parts[i][:-1]

        new_name = '_'.join(name_parts)
        LOGGER.debug('{}new_name: {}'.format(SPACE * 2, new_name))

        # Insert a 'mirrored' name part
        if new_name != joint_name and pm.objExists(new_name):
            name_parts.insert(-1, 'mirrored')
            new_name = '_'.join(name_parts)

        renamed_joint = pm.rename(joint_name, new_name)
        LOGGER.debug('{}renamed_joint: {}'.format(SPACE * 2, renamed_joint))
        renamed_mirrored_joints.append(renamed_joint)

    return renamed_mirrored_joints


def reverse_joint_orient(jnt):
    LOGGER.info('jnt: {}'.format(jnt))
    # jnt_parent = pm.listRelatives(jnt, p=True)[0]
    jnt_children = pm.listRelatives(jnt, c=True, type='transform')[0]

    jnt_children = pm.parent(jnt_children, w=True)
    pm.setAttr('{}.rx'.format(jnt), 180)
    pm.makeIdentity(jnt, apply=True, t=False, r=True, s=False)
    jnt_children = pm.parent(jnt_children, jnt)


def get_joints_orient(root_joint):
    joints = pm.listRelatives(root_joint, ad=True, type='joint')
    LOGGER.info('{} items found:'.format(len(joints)))
    skel_dict = {}
    for jnt in joints:
        LOGGER.info('{}- {}'.format(SPACE, jnt))
        jnt_dict = {}
        for channel in ('jo', 'r'):
            jnt_dict[channel] = pm.getAttr('.'.join([jnt, channel]))
        LOGGER.info('{}- {}'.format(SPACE * 2, jnt_dict))
        skel_dict[jnt] = jnt_dict
    return skel_dict


def set_joints_orient(root_joint, skel_dict):
    joints = pm.listRelatives(root_joint, ad=True, type='joint')
    LOGGER.info('{} items found:'.format(len(joints)))
    for jnt in joints:
        LOGGER.info('{}- {}'.format(SPACE, jnt))

        jnt_dict = skel_dict.get(jnt)
        LOGGER.info('{}- {}'.format(SPACE * 2, jnt_dict))
        for channel, value in jnt_dict.items():
            pm.setAttr('.'.join([jnt, channel]), value)


def get_joint_type_index(type_name):
    """
    Return the most appropriate index for given type_name based on maya
    joint type label built in enum attribute
    :param type_name: Pymonk limbs type (in lower snake case)
    :type type_name: str
    :return: index within the range(0:29)
    :rtype: int
    """
    return LIMB_TYPE_LABELS.index('Other')


# def _get_joint_type_index(type_name):
#     """
#     Return the most appropriate index for given type_name based on maya
#     joint type label built in enum attribute
#     :param type_name: Pymonk limbs type (in lower snake case)
#     :type type_name: str
#     :return: index within the range(0:29)
#     :rtype: int
#     """
#     return LIMB_TYPE_LABELS.index('Other')

#     if type_name is None:
#         return 0
#     elif type_name == 'clavicle':
#         return LIMB_TYPE_LABELS.index('Collar')
#
#     for index, limb_type in enumerate(LIMB_TYPE_LABELS):
#         if type_name == limb_type:
#             return index
#         elif type_name.capitalize() == limb_type:
#             return index
#     LOGGER.warning('Unable to find type_name {} in limb_types'.format(
#         type_name))
#     return LIMB_TYPE_LABELS.index('Other')
