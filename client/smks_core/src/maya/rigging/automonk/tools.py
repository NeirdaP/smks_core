import pymel.core as pm

# Core
from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.smks_utils.logging.indent import Indent

# Core - Maya
from smks_core.src.maya.rigging.automonk.lib import (ALL_ANIM_SET_NAME)
from smks_core.src.maya.rigging.automonk.mel_tools import (build_rig,
                                                           delete_built_rig)
from smks_core.src.maya.sets import get_set_members
from smks_core.src.maya.ui.messages import display_hud_message

from smks_core.src.maya.rigging.orient import reorient_items



def reorient_template_joints(input_items):
    """item, target, up_item"""
    if len(input_items) > 3:
        raise RuntimeError(
            'Please select at most 3 template_joints (target, aiming and up')
    if len(input_items) < 2:
        raise RuntimeError(
            'Please select at least 2 template_joints (target, and aiming')

    template_joints = []
    for _ in input_items:
        template_joints.append(pm.PyNode(_))

    # Duplicate template_joints
    duplicates = []
    for joint in template_joints:
        duplicate = pm.duplicate(joint, po=True)[0]
        duplicates.append(duplicate)

    reorient_items(duplicates)

    joint = template_joints[0]
    duplicate = duplicates[0]

    old_value = joint.jointOrient.get()
    LOGGER.debug('old_value {}'.format(old_value))
    value = duplicate.jointOrient.get()
    LOGGER.debug('value {}'.format(value))
    LOGGER.debug('Applying value {} to joint {}'.format(value, joint))
    joint.jointOrient.set(value)
    LOGGER.debug('joint.jointOrient.get() {}'.format(joint.jointOrient.get()))

    # for axis in ('X', 'Y', 'Z'):
    #     old_value = pm.getAttr('{}.jointOrient{}'.format(joint, axis))
    #     LOGGER.info('old_value {}'.format(old_value))
    #     value = pm.getAttr('{}.jointOrient{}'.format(duplicate, axis))
    #     LOGGER.info('value {}'.format(value))
    #     LOGGER.info('Applying value {} to joint {}'.format(value, joint))
    #     pm.setAttr('{}.jointOrient{}'.format(joint, axis), value)

    LOGGER.debug('Deleting duplicates {}...'.format(duplicates))
    pm.delete(duplicates)

    message = 'Reoriented {}'.format(joint)
    LOGGER.debug(message)
    display_hud_message(message)
    return True


def get_joint_single_child(group):
    """
    Get children joint hierarchy from a jnt group
    """
    grp_children = pm.listRelatives(group, type='transform')
    if len(grp_children) > 1:
        raise ValueError("Expected one child joint, got: \"{}\"".format(
            grp_children))
    child_jnt = grp_children[0]
    return child_jnt


def get_joint_hierarchy(jnt):
    pm.select(jnt, r=True, hi=True)
    # hierarchy = pm.ls(sl=True)
    return pm.ls(sl=True, type='joint')


def list_nodes():
    nodes = pm.ls('*', r=True)
    return set(nodes)


def get_remaining_nodes(indent=0):
    ind = Indent(indent)
    before_nodes = list_nodes()
    build_rig()
    built_nodes = list_nodes()
    delete_built_rig()
    after_nodes = list_nodes()

    LOGGER.info('')
    LOGGER.info('{} before_nodes'.format(len(before_nodes)))
    LOGGER.info('{} built_nodes'.format(len(built_nodes)))
    LOGGER.info('{} after_nodes'.format(len(after_nodes)))

    # remaining_nodes_list = [_ for _ in after_nodes if _ not in before_nodes]
    remaining_nodes = after_nodes.difference(before_nodes)
    LOGGER.info('{} remaining_nodes:'.format(len(remaining_nodes)))
    for node in remaining_nodes:
        LOGGER.info('{}- {}'.format(ind.nt(1), node))

    remaining_transforms = set(pm.ls(remaining_nodes, type='transform'))
    LOGGER.info('{} remaining_transforms:'.format(len(remaining_transforms)))
    for node in remaining_transforms:
        LOGGER.info('{}- {}'.format(ind.nt(1), node))

    other_nodes = remaining_nodes.difference(remaining_transforms)
    LOGGER.info('{} other_nodes:'.format(len(other_nodes)))
    for node in other_nodes:
        LOGGER.info('{}- {}'.format(ind.nt(1), node))


def get_all_controllers():
    """
    Return evey item matching '*_anim' pattern
    (assuming they are all controllers and all of the controllers in the scene)
    """
    return pm.ls('*_anim')


def rename_exception(item):
    print(('Renaming {}...'.format(item.nodeName())))
    pm.rename(item, item.nodeName().replace('_anim', '_ctrl_crv'))


def store_items_reset_attr_data():
    all_controllers = get_set_members(ALL_ANIM_SET_NAME)
    LOGGER.info(f'Storing {len(all_controllers)} controllers reset attribute '
                f'values...')
    store_items_reset_attr_data(all_controllers)


def set_limits(controller):
    """
    Enable limits on given controller and set Min and Max limit attributes
    keyable
    """
    LOGGER.debug(f'Patching {controller} limits...')
    # pm.transformLimits(controller, rx=(0, 0), erx=(1, 1))
    for axis in 'XY':
        for limit in ('min', 'max'):
            # pm.connectAttr(limit_attr, controller.minRotXLimit)
            limit_attr = pm.PyNode(f'{controller}.{limit}Rot{axis}Limit')
            limit_enable_attr = pm.PyNode(f'{limit_attr}Enable')
            limit_enable_attr.set(1)
            limit_attr.set(0, keyable=True)
