import pymel.core as pm

# Core
from smks_core.src.exceptions import SnapTargetError
from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.smks_utils.logging.indent import Indent

# Core - Maya
from smks_core.src.pymel.core.nodes.attributes.utils import add_attr
from smks_core.src.pymel.core.utils import create_controller
from smks_core.src.maya.nodes.dag.hierarchy import add_null
from smks_core.src.maya.nodes.dag.shapes.colors.utils import set_color
from smks_core.src.maya.nodes.dag.shapes.nurbs_curves.presets.enums import (
    ShapePreset)
from smks_core.src.maya.rigging.automonk.lib import (SNAP_TARGET_ATTR,
                                                     PROP_OFFSET_CORE_NAME,
                                                     PROP_CORE_NAME,
                                                     ALL_ANIM_SET_NAME)
from smks_core.src.maya.rigging.automonk.mel_tools import (build_rig,
                                                           delete_built_rig)
from smks_core.src.maya.sets import get_set_members
from smks_core.src.maya.ui.messages import display_hud_message

from smks_core.src.pymel.core.virtual_instances.get import get_pymel_item

from smks_core.src.maya.rigging.orient import reorient_items
from smks_core.src.maya.rigging.display import (set_auto_color as
                                                _set_auto_color)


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


def duplicate_template_joints(
        jnt_root_grp, last_part='jnt', duplicate_last_part='skin', indent=0):
    """
    Duplicate hierarchy of the given joint
    Need to force jointsDisplay on and then refresh if jointsDisplay if off at
    the begining.
    """
    ind = Indent(indent)

    pm.setAttr('size_frame.jointsDisplay', 0)
    pm.setAttr('bodyTemplate_root_grp.v', True)
    pm.refresh()

    jnt_root_grp = get_pymel_item(jnt_root_grp)
    LOGGER.debug('jnt_root_grp: {}'.format(jnt_root_grp))

    # original_matrix = pm.xform(jnt_root_grp, q=True, ws=True, matrix=True)

    global_scale = pm.xform(jnt_root_grp, q=True, ws=True, s=True)

    duplicates = pm.duplicate(jnt_root_grp, rc=True)

    duplicate_jnt_root_grp = duplicates[0]
    pm.makeIdentity(
        duplicate_jnt_root_grp, apply=True, t=False, r=True, s=True)

    duplicate_root_jnt = get_joint_single_child(duplicate_jnt_root_grp)
    root_jnt = get_joint_single_child(jnt_root_grp)

    LOGGER.debug('root_jnt: {}'.format(root_jnt))
    LOGGER.debug('duplicate_root_jnt: {}'.format(duplicate_root_jnt))

    pm.parent(duplicate_root_jnt, w=True, a=True)
    pm.delete(duplicate_jnt_root_grp)

    jnts = get_joint_hierarchy(root_jnt)
    duplicate_jnts = get_joint_hierarchy(duplicate_root_jnt)

    for i, duplicate_jnt in enumerate(duplicate_jnts):
        jnt = jnts[i]
        LOGGER.debug('{}- {}'.format(ind.nt(1), i))
        LOGGER.debug('{}{} (jnt)'.format(ind.nt(2), jnt))
        LOGGER.debug('{}{} (duplicate_jnt)'.format(ind.nt(2), duplicate_jnt))
        if duplicate_jnt.nodeName()[:-1] != jnt.nodeName():
            raise NameError('Name mismatch between jnt and duplicateJnt!')

        constraints = pm.listRelatives(duplicate_jnt, type='constraint')
        if constraints:
            pm.delete(constraints)

        shapes = duplicate_jnt.getShapes()
        if shapes:
            pm.delete(shapes)

        LOGGER.debug('Getting {} relatives...'.format(duplicate_jnt))
        children = pm.listRelatives(duplicate_jnt)
        if children:
            for child in children:
                LOGGER.debug('- child: {}'.format(child))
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
        LOGGER.debug('{}{} (duplicate_jnt renamed)'.format(
            ind.nt(2), duplicate_jnt))

        if not duplicate_jnt.nodeName().endswith(duplicate_last_part):
            raise NameError(
                'Expected a joint name ending with {}, got {}'.format(
                    duplicate_last_part, duplicate_jnt.nodeName()))

        pm.makeIdentity(duplicate_jnt, apply=True, t=False, r=True, s=True)
        LOGGER.debug('{}jnt radius: {}'.format(ind.nt(2), jnt.radius.get()))
        LOGGER.debug('{}current radius: {}'.format(
            ind.nt(2), duplicate_jnt.radius.get()))
        new_radius_value = max(global_scale) * jnt.radius.get()
        LOGGER.debug('{}new_radius_value: {}'.format(
            ind.nt(2), new_radius_value))
        duplicate_jnt.radius.set(new_radius_value)
        LOGGER.debug('{}current radius: {}'.format(
            ind.nt(2), duplicate_jnt.radius.get()))

    # root_matrix = pm.xform(hierarchy[0], q=True, ws=True, matrix=True)
    # if root_matrix != original_matrix:
    #     LOGGER.warning('root_matrix: {}'.format(root_matrix))
    #     LOGGER.warning('original_matrix: {}'.format(original_matrix))
    #     raise ValueError('{} matrix is different from original_matrix')
    return duplicate_jnts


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
    py_holder = get_pymel_item(holder)

    snap_target_attr = add_attr(py_holder, 'string',
                                ln=snap_target_attr, dv=snap_target)
    LOGGER.debug('snap_target_attr: {}'.format(snap_target_attr))

    value = snap_target_attr.get()
    LOGGER.debug('value: {}'.format(value))


def get_snap_target(item, snap_target_attr_name=SNAP_TARGET_ATTR, indent=0):
    ind = Indent(indent)

    LOGGER.debug('Checking if item exists...')
    if not pm.objExists(item):
        raise NameError('Given item \'{}\' does not exist'.format(item))
    LOGGER.debug('{}Yes.'.format(ind.nt(1)))

    item = get_pymel_item(item)

    LOGGER.debug('Checking if attribute exists...')
    full_attr_name = '{}.{}'.format(item, snap_target_attr_name)
    LOGGER.debug('full_attr_name: {}'.format(full_attr_name))
    if not pm.objExists(full_attr_name):
        LOGGER.debug('{}No.'.format(ind.nt(1)))
        raise AttributeError(
            'Item \'{}\' does not have any \'{}\' attribute'.format(
                item, snap_target_attr_name))
    LOGGER.debug('{}Yes.'.format(ind.nt(1)))

    snap_target_attr = pm.PyNode(full_attr_name)

    LOGGER.debug('Checking if snap_target exists...')
    snap_target = snap_target_attr.get()
    namespace = item.namespace()
    if namespace:
        LOGGER.info('item {} has a namespace. Adding it to snap_target...')
        snap_target = '{}{}'.format(namespace, snap_target)
    LOGGER.info('snap_target: {}'.format(snap_target))
    if not pm.objExists(snap_target):
        raise NameError(
            'No snap_target item named \'{}\' exists in the scene'.format(
                snap_target))
    LOGGER.debug('{}Yes.'.format(ind.nt(1)))

    return snap_target


def check_snap_targets(items_to_snap):
    snap_targets = []
    exception_occured = False
    for item in items_to_snap:
        try:
            snap_target = get_snap_target(item)
            snap_targets.append([item, snap_target])
        except Exception as e:
            exception_occured = True
            snap_targets.append([item, str(e)])
    if exception_occured:
        raise SnapTargetError(snap_targets)


def create_prop_anim(side='center'):
    prop_offset_anim = create_controller(core_name=PROP_OFFSET_CORE_NAME,
                                         shape_preset='Sphere', side=side)
    prop_anim = create_controller(core_name=PROP_CORE_NAME,
                                  shape_preset=ShapePreset.CUBE, side=side)
    set_color(prop_anim, 'green')
    pm.parent(prop_offset_anim, prop_anim)
    controller_null = add_null(prop_anim)
    LOGGER.debug('Added controller_null: {}'.format(controller_null))


def get_all_controllers():
    """
    Return evey item matching '*_anim' pattern
    (assuming they are all controllers and all of the controllers in the scene)
    """
    return pm.ls('*_anim')

def set_auto_color():
    _set_auto_color(get_all_controllers())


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
