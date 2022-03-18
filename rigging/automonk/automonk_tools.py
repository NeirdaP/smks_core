import os
# import maya.cmds
from maya import mel
import pymel.core as pm
from smks_core.pipe import path_tools
from smks_core.rigging import orient
from smks_core.logging import LOGGER, Indent
from smks_core.rigging import rig_tools
from smks_core.utils.maya import display
from smks_core.utils.maya import pymel_tools
from smks_core.utils.maya import attributes
from smks_core.rigging import display as rig_display
from .lib import SNAP_TARGET_ATTR, PROP_CORE_NAME, PROP_OFFSET_CORE_NAME
from .lib import PROP_OFFSET_ANIM


def patch_hand_jnt_shape(hand_jnt='l_hand_jnt'):
    """
    function that creates a shiftedCube as shape of the body Template hand
    joint
    """
    hand_jnt = pymel_tools.get_pymel_item(hand_jnt)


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
    hierarchy = pm.ls(sl=True)
    return pm.ls(sl=True, type='joint')


def duplicate_template_joints(
        jnt_root_grp, last_part='jnt', duplicate_last_part='skin', indent=0):
    """
    Duplicate hierarchy of the given joint
    Need to force jointsDisplay on and then refresh if jointsDisplay if off at
    the begining.
    """
    ind = Indent(indent)

    pm.setAttr('size_frame.jointsDisplay', 0)
    pm.refresh()

    jnt_root_grp = pymel_tools.get_pymel_item(jnt_root_grp)
    LOGGER.info('jnt_root_grp: {}'.format(jnt_root_grp))

    # original_matrix = pm.xform(jnt_root_grp, q=True, ws=True, matrix=True)

    global_scale = pm.xform(jnt_root_grp, q=True, ws=True, s=True)

    duplicates = pm.duplicate(jnt_root_grp, rc=True)

    duplicate_jnt_root_grp = duplicates[0]
    pm.makeIdentity(
        duplicate_jnt_root_grp, apply=True, t=False, r=True, s=True)

    duplicate_root_jnt = get_joint_single_child(duplicate_jnt_root_grp)
    root_jnt = get_joint_single_child(jnt_root_grp)

    LOGGER.info('root_jnt: {}'.format(root_jnt))
    LOGGER.info('duplicate_root_jnt: {}'.format(duplicate_root_jnt))

    pm.parent(duplicate_root_jnt, w=True, a=True)
    pm.delete(duplicate_jnt_root_grp)

    jnts = get_joint_hierarchy(root_jnt)
    duplicate_jnts = get_joint_hierarchy(duplicate_root_jnt)

    for i, duplicate_jnt in enumerate(duplicate_jnts):
        jnt = jnts[i]
        LOGGER.info('{}- {}'.format(ind.nt(1), i))
        LOGGER.info('{}{} (jnt)'.format(ind.nt(2), jnt))
        LOGGER.info('{}{} (duplicate_jnt)'.format(ind.nt(2), duplicate_jnt))
        if duplicate_jnt.nodeName()[:-1] != jnt.nodeName():
            raise NameError('Name mismatch between jnt and duplicateJnt!')

        constraints = pm.listRelatives(duplicate_jnt, type='constraint')
        if constraints:
            pm.delete(constraints)

        shapes = duplicate_jnt.getShapes()
        if shapes:
            pm.delete(shapes)

        LOGGER.info('Getting {} relatives...'.format(duplicate_jnt))
        children = pm.listRelatives(duplicate_jnt)
        if children:
            for child in children:
                LOGGER.info('- child: {}'.format(child))
                if child.type() != 'joint':
                    raise TypeError(
                        'Expected only joint typed children, got {}'.format(
                            child.type()))
        last_name_part = duplicate_jnt.nodeName().split('_')[-1]
        if last_part not in last_name_part:
            raise NameError(
                'Expected a last name part containing {}, got {}'.format(
                    last_part, last_name_part))
        new_name = duplicate_jnt.replace(last_name_part, 'skin')
        if pm.objExists(new_name):
            raise NameError(
                'Cannot duplicate bodyTemplate joint: An item nammed {} '
                'already exist.'.format(new_name))
        pm.rename(duplicate_jnt, new_name)
        LOGGER.info('{}{} (duplicate_jnt renamed)'.format(
            ind.nt(2), duplicate_jnt))

        if not duplicate_jnt.nodeName().endswith(duplicate_last_part):
            raise NameError(
                'Expected a joint name ending with {}, got {}'.format(
                    duplicate_last_part, duplicate_jnt.nodeName()))

        pm.makeIdentity(duplicate_jnt, apply=True, t=False, r=True, s=True)
        LOGGER.info('{}jnt radius: {}'.format(ind.nt(2), jnt.radius.get()))
        LOGGER.info('{}current radius: {}'.format(
            ind.nt(2), duplicate_jnt.radius.get()))
        new_radius_value = max(global_scale) * jnt.radius.get()
        LOGGER.info('{}new_radius_value: {}'.format(
            ind.nt(2), new_radius_value))
        duplicate_jnt.radius.set(new_radius_value)
        LOGGER.info('{}current radius: {}'.format(
            ind.nt(2), duplicate_jnt.radius.get()))

    # root_matrix = pm.xform(hierarchy[0], q=True, ws=True, matrix=True)
    # if root_matrix != original_matrix:
    #     LOGGER.warning('root_matrix: {}'.format(root_matrix))
    #     LOGGER.warning('original_matrix: {}'.format(original_matrix))
    #     raise ValueError('{} matrix is different from original_matrix')
    return duplicate_jnts


def get_am_src():
    import supa
    supa_file_path = os.path.dirname(supa.__file__)
    am_src_path = os.path.join(
        supa_file_path, 'lib', 'mel_tools', 'am', 'amSrc.mel')

    maya_am_src_path = path_tools.get_maya_path(am_src_path)
    return maya_am_src_path


def run_am_src():
    am_scr_path = get_am_src()
    print('Sourcing {}'.format(am_scr_path))
    mel.eval('source \"{}\";'.format(am_scr_path))


def source_mel(file, ):
    try:
        mel.eval('amSrc(amPath()+\"{}\");'.format(file))
    except Exception as e:
        import traceback
        traceback.print_exc(e)
        run_am_src()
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


def set_snap_target(holder, snap_target, snap_target_attr=SNAP_TARGET_ATTR):
    """Set string attribute value to hold snap_target item name"""
    py_holder = pymel_tools.get_pymel_item(holder)

    snap_target_attr = attributes.add_attr(
        py_holder, 'string', ln=snap_target_attr, dv=snap_target)
    LOGGER.info('snap_target_attr: {}'.format(snap_target_attr))

    value = snap_target_attr.get()
    LOGGER.info('value: {}'.format(value))


def get_snap_target(item, snap_target_attr=SNAP_TARGET_ATTR):
    snap_target = pm.Attribute('{}.{}'.format(item, snap_target_attr))
    if not pm.objExists(snap_target):
        raise NameError(
            'No snap_target named {} exist in the scene'.format(
                snap_target))
    return snap_target.get()


def create_prop_anim():
    from smks_core.rigging import create
    prop_offset_anim = create.controller(
        core_name=PROP_OFFSET_CORE_NAME,
        shape_preset='Sphere')
    prop_anim = create.controller(
        core_name=PROP_CORE_NAME,
        shape_preset='Cube')
    display.set_color(prop_anim, 'green')
    pm.parent(prop_offset_anim, prop_anim)
    controller_null = rig_tools.add_null(prop_anim)
    LOGGER.info('Added controller_null: {}'.format(controller_null))


def patch_prop_offset():
    LOGGER.info('Patching propOffset...')
    ref_matrix = pm.xform(PROP_OFFSET_ANIM, q=True, ws=True, matrix=True)
    prop_parents = pm.ls('*propOffset*parent')
    for prop_parent in prop_parents:
        pm.xform(prop_parent, ws=True, matrix=ref_matrix)
    LOGGER.info('Patch propOffset Done.')


def get_all_controllers():
    """
    Return evey item matching '*_anim' pattern
    (assuming they are all controllers and all of the controllers in the scene)
    """
    return pm.ls('*_anim')


def set_auto_color():
    rig_display.set_auto_color(get_all_controllers())


def patch_limb_3_fk():
    for side in 'lr':
        for limb in 'arm', 'leg':
            controllers = pm.ls(
                '{}_{}_3_fk_anim'.format(side, limb), type='transform')
            anim_set = pm.ls(
                '{}_{}_anim_set'.format(side, limb), type='objectSet')[0]
            controllers = pm.ls(
                '{}_{}_3_skin'.format(side, limb), type='joint')
            print('anim_set: {}'.format(anim_set))
            for controller in controllers:
                keyable_attrs = pm.listAttr(controllers, k=True)
                for attr in keyable_attrs:
                    pymel_attr = pm.Attribute('{}.{}'.format(controller, attr))
                    pymel_attr.set(lock=True)
                for shape in controller.getShapes():
                    shape.v.set(False)
                pm.sets(anim_set, rm=controller)
