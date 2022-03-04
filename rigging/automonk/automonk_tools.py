from smks_core.logging import LOGGER
# import maya.cmds
import pymel.core as pm
from smks_core.rigging import orient
from smks_core.utils.maya import display
from smks_core.utils.maya import pymel_tools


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

    orient.reorient_items(duplicates)

    joint = template_joints[0]
    duplicate = duplicates[0]

    old_value = joint.jointOrient.get()
    LOGGER.info('old_value {}'.format(old_value))
    value = duplicate.jointOrient.get()
    LOGGER.info('value {}'.format(value))
    LOGGER.info('Applying value {} to joint {}'.format(value, joint))
    joint.jointOrient.set(value)
    LOGGER.info('joint.jointOrient.get() {}'.format(joint.jointOrient.get()))

    # for axis in ('X', 'Y', 'Z'):
    #     old_value = pm.getAttr('{}.jointOrient{}'.format(joint, axis))
    #     LOGGER.info('old_value {}'.format(old_value))
    #     value = pm.getAttr('{}.jointOrient{}'.format(duplicate, axis))
    #     LOGGER.info('value {}'.format(value))
    #     LOGGER.info('Applying value {} to joint {}'.format(value, joint))
    #     pm.setAttr('{}.jointOrient{}'.format(joint, axis), value)

    LOGGER.info('Deleting duplicates {}...'.format(duplicates))
    pm.delete(duplicates)

    message = 'Reoriented {}'.format(joint)
    LOGGER.info(message)
    display.message(message)
    return True


def delete_built_rig():
    for side in 'lr':
        eye_msh_grp = pymel_tools.get_pymel_item('{}_eye_msh_grp'.format(side))
        pm.delete(eye_msh_grp)

