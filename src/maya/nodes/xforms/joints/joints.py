"""Joints Module."""
import pymel.core as pm
from maya import cmds

from smks_core.src.logging.singletons import LOGGER
from smks_core.src.python.maths.constants import DEFAULT_MIRROR_PLANE
from smks_core.src.python.maths.vectors.data_formats import Vector3

LIMB_TYPE_LABELS = (None,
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
                    'Foot Thumb')


def get_radius(item):
    """Return item radius."""
    radius = 1.0  # default radius
    if pm.nodeType(item) == 'joint':
        return pm.getAttr('{}.radius'.format(item))
    else:
        LOGGER.warning(f"item '{item}' is not a joint thus a default radius of "
                       f"1.0 will be used.")
    return radius


def get_joint_radius(joint_name: str) -> float:
    return cmds.getAttr(f'{joint_name}.radius')


def get_main_axis_old(item, tolerance=0.001):
    """Get Main Axis (Deprecated)."""
    main_axis = None
    translates = pm.xform(item, query=True, t=True)

    main_axis = [0, 0, 0]
    for i in range(len(main_axis)):
        if abs(translates[i]) > tolerance:
            main_axis[i] = translates[i] / abs(translates[i])
    return main_axis


def set_draw_style(items, state_index):
    """Set items' draw style."""
    if state_index not in list(range(3)):
        LOGGER.error(f'Invalid state_index {state_index} to set draw style')
        return False
    for item in items:
        pm.setAttr(f'{item}.drawStyle', state_index)


def valid_axis(axis):
    """Return True if given axis is valid or False otherwise."""
    x, y, z = axis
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

    listed_homonyms = pm.ls(item, long=True)

    chain_main_axis = [0, 0, 0]
    if listed_homonyms:
        if len(listed_homonyms) > 1:
            raise RuntimeError(f"More than one item is named like child: "
                               f"'{child}'.")
        else:
            item = listed_homonyms[0]

    if child_parent != item:
        raise RuntimeError(f"child_item '{child}' is not an actual child of "
                           f"item '{item}'.")
        # raise RuntimeError(message)

    # translates = pm.getAttr('.'.join((str(child), 't')))[0]
    translates = child.translate.get()
    abs_translates = [abs(t) for t in translates]
    max_value = max(abs_translates)
    for i, abs_translate in enumerate(abs_translates):
        if abs_translate == max_value:
            if not abs_translate:
                raise RuntimeError(f'Max translate for item {item} is: '
                                   f'{abs_translate}')
            chain_main_axis[i] = translates[i] / abs_translate
    return tuple(chain_main_axis)


def get_smart_main_axis(main_item, ref_item):
    """Get Smart Main Axis."""
    main_axis = get_main_axis(main_item, ref_item)
    valid_main_axis = valid_axis(main_axis)
    if not valid_main_axis:
        main_duplicate = pm.duplicate(main_item, po=True)[0]
        ref_duplicate = pm.duplicate(ref_item, po=True)[0]
        pm.parent(ref_duplicate, main_duplicate)
        main_axis = get_main_axis(main_duplicate, ref_duplicate)
        valid_main_axis = valid_axis(main_axis)
        pm.delete(main_duplicate, ref_duplicate)
    if valid_main_axis:
        return main_axis
    else:
        msg = f"Unable to get any valid main axis from ref_item '{ref_item}'."
        LOGGER.error(msg)
        raise RuntimeError(msg)


def mirror_joint(joint, mirror_plane: Vector3=DEFAULT_MIRROR_PLANE):
    """Mirror given joints and rename them appropriately."""
    joints_to_mirror = [joint]
    relatives = pm.listRelatives(joint, ad=True)
    joints_to_mirror.extend(list(reversed(relatives)))

    mirrored_joints = pm.mirrorJoint(joint,
                                     mirrorYZ=mirror_plane.x,
                                     mirrorXZ=mirror_plane.y,
                                     mirrorXY=mirror_plane.z,
                                     mirrorBehavior=True)

    joints_to_mirror_length = len(joints_to_mirror)
    mirrored_joints_length = len(mirrored_joints)
    if joints_to_mirror_length != mirrored_joints_length:
        raise IndexError(f'joints_to_mirror ({joints_to_mirror_length}) and '
                         f'mirrored joints ({mirrored_joints_length}) have '
                         f'different lengths.')

    # Rename mirrored_joints
    renamed_mirrored_joints = []
    replace_table = {'l': 'r', 'r': 'l'}
    for j, joint_name in enumerate(mirrored_joints):
        name_parts = str(joint_name).split('_')
        for i, name_part in enumerate(name_parts):
            if name_part in replace_table:
                name_parts[i] = replace_table.get(name_part)

        joint_name_last_character = name_part[-1][-1]
        joints_to_mirror_last_character = str(joints_to_mirror[j])[-1]
        if joint_name_last_character.isdigit():
            if not joints_to_mirror_last_character.isdigit():
                name_parts[i] = name_parts[i][:-1]
            else:
                if joint_name_last_character != \
                        joints_to_mirror_last_character:
                    name_parts[i] = name_parts[i][:-1]

        new_name = '_'.join(name_parts)

        # Insert a 'mirrored' name part
        if new_name != joint_name and pm.objExists(new_name):
            name_parts.insert(-1, 'mirrored')
            new_name = '_'.join(name_parts)

        renamed_joint = pm.rename(joint_name, new_name)
        renamed_mirrored_joints.append(renamed_joint)

    return renamed_mirrored_joints


def reverse_joint_orient(jnt):
    # jnt_parent = pm.listRelatives(jnt, p=True)[0]
    jnt_children = pm.listRelatives(jnt, c=True, type='transform')[0]

    jnt_children = pm.parent(jnt_children, w=True)
    pm.setAttr('{}.rx'.format(jnt), 180)
    pm.makeIdentity(jnt, apply=True, t=False, r=True, s=False)
    jnt_children = pm.parent(jnt_children, jnt)


def get_joints_orient(root_joint):
    joints = pm.listRelatives(root_joint, ad=True, type='joint')
    skel_dict = {}
    for jnt in joints:
        jnt_dict = {}
        for channel in ('jo', 'r'):
            jnt_dict[channel] = pm.getAttr('.'.join([jnt, channel]))
        skel_dict[jnt] = jnt_dict
    return skel_dict


def set_joints_orient(root_joint, skel_dict):
    joints = pm.listRelatives(root_joint, ad=True, type='joint')
    for jnt in joints:
        jnt_dict = skel_dict.get(jnt)
        for channel, value in jnt_dict.items():
            pm.setAttr('.'.join([jnt, channel]), value)


def get_joint_type_index(type_name: str) -> int:
    """
    Return the most appropriate index for given type_name based on maya
    joint type label built in enum attribute
    Args:
        type_name: Pymonk limbs type (in lower snake case)

    Returns:
        index within range(30)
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


def add_circle_shape_to_joint(joint):
    """
    Add a NurbsCircle shape to given joint.
    Args:
        joint:

    Returns:

    """
    assert isinstance(joint, pm.nt.Joint), f'Expected joint, got: {joint}.'
    shape = pm.createNode('nurbsCurve', p=joint, n=f'{joint}Shape')
    circle_node = pm.createNode('makeNurbCircle', n=f'{joint}_mnc')
    circle_node.outputCurve.connect(shape.create)
    joint.radius.connect(circle_node.radius)
    shape.lineWidth.set(8)


def disconnect_inverse_scale(joint: pm.nt.Joint):
    """
    Disconnecting whatever is connected to
    Args:
        joint (pm.nt.Joint): joint node

    Returns:
        None
    """
    joint.inverseScale.disconnect()


def disconnect_inverse_scales(joints):
    for joint in joints:
        disconnect_inverse_scale(joint)


def add_circle_shape_to_joints(joints):
    for joint in joints:
        add_circle_shape_to_joint(joint)
