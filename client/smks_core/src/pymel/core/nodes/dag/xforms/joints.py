from pymel import core as pm
from pymel.core import PyNode
from pymel.core.nodetypes import Joint

from smks_core.src.smks_utils.linguistics import SideName
from smks_core.src.smks_utils.logging import LOGGER


def nodes_are_joints(nodes: list[PyNode]):
    return all([isinstance(_, Joint) for _ in nodes])


def get_radius(item) -> float:
    """Return item radius."""
    radius = 1.0  # default radius
    if pm.nodeType(item) == 'joint':
        return pm.getAttr(f'{item}.radius')
    else:
        LOGGER.warning(f"item '{item}' is not a joint thus a default radius "
                       f"of 1.0 will be used.")
    return radius


def set_draw_style(items, state_index):
    """Set items' draw style."""
    if state_index not in list(range(3)):
        LOGGER.error(f'Invalid state_index {state_index} to set draw style')
        return False
    for item in items:
        pm.setAttr(f'{item}.drawStyle', state_index)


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


def set_joint_side(item: Joint, side_override: SideName):
    if side_override is None:
        side_index = SideName.NONE.value
    elif side_override is SideName.EXPLICIT_CENTER:
        side_index = SideName.CENTER.value
    else:
        side_index = side_override.value

    item.side.set(side_index)
