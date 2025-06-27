from maya import cmds
from pymel.core.nodetypes import Transform

from smks_core.src.logging.singletons import LOGGER
from smks_core.src.pymonk.core.maya.limb_hierarchy_tools import (
    get_child_of_types, get_children_limbs)
from smks_core.src.pymonk.core.maya.maya_limbs.maya_limb import MayaLimb
from smks_core.src.maya.rigging.switch_kinematics import (snap_item,
                                                          snap_ik_tip)


def snap_if_exist(item_to_snap: Transform, snap_target: Transform):
    try:
        snap_item(item_to_snap, snap_target)
    except AssertionError as e:
        LOGGER.warning(str(e))


def snap_limb_ik_tip(limb: MayaLimb):
    """
    Get a hand of foot limb among given limb's children, and update its
    length1 and length2 attribute values.
    Args:
        limb:

    Returns:

    """
    LOGGER.info(f'limb.type is: {limb.type}')
    child = get_child_of_types(limb, ['hand', 'foot'])
    LOGGER.info(f'Found child of type: {child}')

    for i, fk_anim in enumerate(limb.fk_anims):
        value = cmds.getAttr(f'{fk_anim}.s{child.abs_aim_axis_name}') - 1
        attr = f'{child.ik_base_anim}.length{i + 1}_offset'
        LOGGER.info(f'Setting attr: {attr} to value: {value}')
        cmds.setAttr(attr, value)

    item_to_snap = child.ik_base_anim
    snap_target = child.ik_base_snap
    if not snap_target:
        snap_target = child.fk_anims[0]
    snap_ik_tip(item_to_snap, snap_target)


def set_limb_ik_mode(limb: MayaLimb, recursive: bool=False):

    item_to_snap = limb.ik_base_anim
    snap_target = limb.ik_base_snap
    if not snap_target:
        snap_target = limb.fk_anims[0]

    if limb.type in ('arm', 'leg'):
        snap_limb_ik_tip(limb)

    if limb.type not in ('hand', 'foot'):
        snap_if_exist(item_to_snap, snap_target)
        snap_if_exist(limb.ik_pv_anim, limb.fk_pv)

    if recursive:
        for child in get_children_limbs(limb):
            set_limb_ik_mode(child, recursive=recursive)


def set_limb_fk_mode(limb: MayaLimb, recursive=False):
    fk = limb.fk
    if fk:
        return f'{limb.unique_label} is already in fk mode.'
    ik_joints = limb.ik_joints
    fk_anims = limb.fk_anims
    for fk_anim, ik_joint in zip(fk_anims, ik_joints):
        snap_item(fk_anim, ik_joint)

    if recursive:
        for child in get_children_limbs(limb):
            set_limb_fk_mode(child, recursive=recursive)


def disable_auto_orient(limb: MayaLimb, time=None, recursive: bool=False):
    """
    Disable the auto orient feature to ensure the FK > IK matching is
    accurate. The auto_orient, when enables, induces a bias when
    orienting clavicle, then wrist, since wrist drives the clavicles back.
    Args:
        limb:
        time:
        recursive:

    Returns:

    """
    if time is None:
        time = cmds.currentTime(q=True)
    value = 0
    for anim in limb.ik_anims:
        for top_limb in ('clavicle', 'hip'):
            attr_name = f'{anim}.{top_limb}_auto_orient'
            if cmds.objExists(attr_name):
                LOGGER.info(f'Disabling {attr_name}...')
                cmds.setAttr(attr_name, value)
                cmds.setKeyframe(attr_name, t=(time, time), value=value)
    if recursive:
        for child in get_children_limbs(limb):
            disable_auto_orient(child, recursive=recursive)
