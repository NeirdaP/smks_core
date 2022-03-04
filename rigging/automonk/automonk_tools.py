from smks_core.logging import LOGGER
# import maya.cmds
import pymel.core as pm
from smks_core.rigging import orient
from maya import mel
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


def source_mel(file):
    mel.eval('amSrc(amPath()+\"{}\");'.format(file))


def source_autoMonk2():
    source_mel('autoMonk2.mel')


def build_rig(
        root_jnt='c_root_jnt',
        teethHigh=None,
        teethLow=None,
        foot_pivot=0,
        mocap=0,
        global_scale_minus=0,
        deleteTemplateGrps=0,
        rotate_orders_patch=1,
        import_body_picker=1,
        import_facial_picker=1,
        shoulder_twist_patch=1,
        auto_color_controllers=1):

    if teethHigh is None:
        teethHigh = '\"\"'
    if teethLow is None:
        teethLow = '\"\"'

    options = (
        mocap,
        global_scale_minus,
        deleteTemplateGrps,
        rotate_orders_patch,
        import_body_picker,
        import_facial_picker,
        shoulder_twist_patch,
        auto_color_controllers
    )
    LOGGER.info('options: {}'.format(options))

    options_str = ', '.join([str(_) for _ in options])
    LOGGER.info('options_str: {}'.format(options_str))

    # source_cmd = 'amSrc(amPath()+\"autoMonk2.mel\");'
    # mel.eval(source_cmd)
    source_autoMonk2()

    cmd = ('autoMonk2(\"%s\", { %s, %s }, %d, { %s });' % (
        root_jnt, teethHigh, teethLow, foot_pivot, options_str))

    LOGGER.info('cmd: {}'.format(cmd))
    mel.eval(cmd)


def delete_built_rig():
    source_autoMonk2()
    cmd = ('deleteAutoMonkBuild();')
    LOGGER.info('cmd: {}'.format(cmd))
    mel.eval(cmd)

def list_nodes():
    nodes = pm.ls('*', r=True)
    return nodes

def get_remaining_nodes():
    before_nodes = list_nodes()
    build_rig()
    built_nodes = list_nodes()
    delete_built_rig()
    after_nodes = list_nodes()

    LOGGER.info('{} before_nodes'.format(len(before_nodes)))
    LOGGER.info('{} built_nodes'.format(len(built_nodes)))
    LOGGER.info('{} after_nodes'.format(len(after_nodes)))
