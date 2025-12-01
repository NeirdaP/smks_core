from pymel import core as pm

from smks_core.src.exceptions import SnapTargetError
from smks_core.src.maya.decorators import undoable
from smks_core.src.maya.core.nodes.attributes.connections import (
    get_output_connections, connect_attributes)
from smks_core.src.maya.core.nodes.dag.hierarchy import add_null
from smks_core.src.maya.core.nodes.dag.shapes.colors.utils import set_color
from smks_core.src.maya.core.nodes.dag.shapes.nurbs_curves.presets.enums import \
    ShapePreset
from smks_core.src.maya.core.nodes.dg.operation_nodes import \
    create_add_double_linear
from smks_core.src.maya.rigging.automonk.lib import (SNAP_TARGET_ATTR,
                                                     PROP_OFFSET_CORE_NAME,
                                                     PROP_CORE_NAME)
from smks_core.src.maya.rigging.automonk.patch import (
    remove_attributes_by_type, create_super_master_from_offset_anim)
from smks_core.src.maya.rigging.automonk.tools import (get_all_controllers,
                                                       get_joint_single_child,
                                                       get_joint_hierarchy)
from smks_core.src.maya.rigging.switch_kinematics import (snap_item, set_value,
                                                          get_fk_items_to_snap,
                                                          get_ik_items_to_snap)
from smks_core.src.pymel.core.constraint_utils import create_constraint

from smks_core.src.pymel.core.nodes.attributes import add_attr
from smks_core.src.pymel.core.nodes.utils import add_proxy_attributes
from smks_core.src.pymel.core.utils import (create_controller,
                                            set_auto_color as _set_auto_color)
from smks_core.src.pymel.core.virtual_instances.utils import get_pymel_item
from smks_core.src.smks_utils.logging import print_list, LOGGER, Indent, get_
from smks_core.src.smks_utils.python import check_type


def eyeball_fade_limit(side, dv=0.01):
    anim_name = '{}_eye_anim'.format(side)
    crv_name = '{}_eye_eyeballFadeLimit_crv'.format(side)
    if pm.ls(anim_name) and pm.ls(crv_name):
        anim = pm.PyNode(anim_name)
        crv = pm.PyNode(crv_name)

        attr_name = 'eyeballFadeLimitOffset'
        ctrl_attr = add_attr(anim, 'double', attr_name, min_value=0.0,
                             max_value=1.0, dv=dv)

        pm.connectAttr(ctrl_attr, crv.tz)
    else:
        print(('Found {} anim_name'.format(pm.ls(anim_name))))
        print(('Found {} crv_name'.format(pm.ls(crv_name))))
        print('Aborted.')


def eye_attributes(item_name=None, side=None):
    # from smks_core.utils.maya.attributes.connections import \
    #     get_input_connections
    # from smks_core.rigging.attributes.proxy import add_proxy_attributes

    # adl_nodes = pm.ls('*_adl')

    # Get list of attributes_to_add from hand made left eye
    # attributes_to_add = []
    # for node in adl_nodes:
    #     # print(node)
    #     input_connections = get_input_connections(node)
    #     # print(input_connections)
    #     for connection in input_connections:
    #         if 'l_eye_anim.' in str(connection):
    #             attributes_to_add.append(connection.attrName())
    # for attribute in attributes_to_add:
    #     print(attribute)

    check_type(item_name, str, 'item_name')

    if side is not None and item_name is not None:
        raise RuntimeError(
            'Expected either side or item_name, got {}, {}'.format(
                side, item_name))

    if side is not None:
        source_item = pm.PyNode('{}_eye_anim'.format(side))
    elif item_name is not None:
        source_item = pm.PyNode(item_name)

    attr_names = pm.listAttr(source_item, ud=True)

    attrs = [
        pm.Attribute('{}.{}'.format(source_item, attr_name)) for attr_name in
        attr_names]

    print_list(attrs, 'attrs')

    attrs_after_remove = remove_attributes_by_type(attrs, 'string')

    print_list(attrs_after_remove, 'attrs_after_remove')

    parent_item = source_item.getParent()
    proxy_attributes = add_proxy_attributes(
        source_item,
        parent_item,
        attr_names,
        input=False,
        output=True,
        force=True,
        lock=False,
        add=False)

    print_list(proxy_attributes, 'proxy_attributes')

    attributes_to_add = ['eyeballFadeLength', 'irisHScale', 'irisInDepth',
                         'irisOutDepthOffset', 'irisOutSizeOffset',
                         'irisRadius', 'irisVScale', 'pupilDepth',
                         'pupilHScale', 'pupilRadius', 'pupilVScale',
                         'specularHOffset', 'specularHScale', 'specularRadius',
                         'specularVOffset', 'specularVScale', ]
    kwargs = {'force': True, 'lock': False}
    for attribute_name in attributes_to_add:
        original_attribute = pm.PyNode(f'{source_item.name()}.{attribute_name}')
        proxy_attribute = pm.PyNode(f'{parent_item}.{attribute_name}')
        output_connections = get_output_connections(proxy_attribute)
        proxy_adl = create_add_double_linear('{}_proxy'.format(attribute_name))
        connect_attributes(original_attribute, proxy_adl.input1, **kwargs)
        connect_attributes(proxy_attribute, proxy_adl.input2, **kwargs)
        final_proxy_attribute = proxy_adl.output
        for connection in output_connections:
            connect_attributes(final_proxy_attribute, connection, **kwargs)
        pm.disconnectAttr(original_attribute, proxy_attribute)
        # Disable attributes' min/max
        pm.addAttr(original_attribute, e=True, hasMinValue=False,
                   hasMaxValue=False)
        original_attribute.set(0)


@undoable
def patch_eye(offset_anim='joint1__offset_anim', lattice='joint1__ffdLattice',
              aim_pos_off_nulll='joint1__aim_position_offset_null',
              anim_grp='joint1__anim_grp'):
    """Patch an eye gneerated with amNurbsEye (MEL)."""
    super_master = create_super_master_from_offset_anim(offset_anim)
    for follower in (lattice, aim_pos_off_nulll, anim_grp):
        for constraint_type in ('parent', 'scale'):
            create_constraint([super_master], follower, constraint_type,
                              maintain_offset=True)


def hand_jnt_shape(hand_jnt='l_hand_jnt'):
    """
    function that creates a shiftedCube as shape of the body Template hand
    joint
    """
    hand_jnt = get_pymel_item(hand_jnt)


def set_snap_target(holder, snap_target, snap_target_attr=SNAP_TARGET_ATTR):
    """Set string attribute value to hold snap_target item name"""
    py_holder = get_pymel_item(holder)

    snap_target_attr = add_attr(py_holder, 'string',
                                ln=snap_target_attr, dv=snap_target)
    LOGGER.debug('snap_target_attr: {}'.format(snap_target_attr))

    value = snap_target_attr.get()
    LOGGER.debug('value: {}'.format(value))


def create_prop_anim(side='center'):
    prop_offset_anim = create_controller(core_name=PROP_OFFSET_CORE_NAME,
                                         shape_preset='Sphere', side=side)
    prop_anim = create_controller(core_name=PROP_CORE_NAME,
                                  shape_preset=ShapePreset.CUBE, side=side)
    set_color(prop_anim, 'green')
    pm.parent(prop_offset_anim, prop_anim)
    controller_null = add_null(prop_anim)
    LOGGER.debug('Added controller_null: {}'.format(controller_null))


def set_auto_color():
    _set_auto_color(get_all_controllers())


def snap_targets(update_snaps=True):

    for side in 'lr':
        if update_snaps:
            pm.xform(
                '{}_foot_ik_snap'.format(side),
                ws=True,
                matrix=pm.xform(
                    '{}_foot_ik_anim'.format(side),
                    q=True, ws=True, matrix=True))
            pm.xform(
                '{}_foot_fk_snap'.format(side),
                ws=True,
                matrix=pm.xform(
                    '{}_foot_fk_anim'.format(side),
                    q=True, ws=True, matrix=True))
        holder = '{}_foot_ik_anim'.format(side)
        snap_target = '{}_foot_ik_snap'.format(side)
        set_snap_target(holder, snap_target)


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


def snap_items(items_to_snap, switch_attr, set_values=1):
    """
    Snap each item in the items_to_snap list with their declared snap_target
    """
    LOGGER.debug(f'{get_(0)}Snapping {len(items_to_snap)} items...')
    for item_to_snap in items_to_snap:
        snap_target = get_snap_target(item_to_snap)
        LOGGER.debug(f'{get_(1)}- {item_to_snap} -> {snap_target}')
        if set_values:
            snap_item(item_to_snap, snap_target)
    set_value(switch_attr)
    LOGGER.debug(f'{get_(1)}switch_attr.get(): {switch_attr.get()}')


def get_items_to_snap(
        switch_attr, namespace, side, limb, limb_increment, indent=0):
    ind = Indent(indent)

    current_state = switch_attr.get()
    LOGGER.debug('current_state: {}'.format(ind.nt(1), current_state))

    LOGGER.debug("{}Listing items to snap...".format(ind.nt(1)))
    if current_state == 1:
        # Limb is currently in IK Mode, Snapping FK to IK before Switch
        kinematics_mode = 'Fk'
        items_to_snap = get_fk_items_to_snap(
            namespace, side, limb, limb_increment)
    else:
        # Limb is currently in FK Mode, Snapping IK to FK before Switch
        kinematics_mode = 'Ik'
        items_to_snap = get_ik_items_to_snap(
            namespace, side, limb, limb_increment)
    LOGGER.debug('{}items_to_snap ({}): {}'.format(
        ind.nt(1), len(items_to_snap), items_to_snap))
    LOGGER.debug('{}kinematics_mode: {}'.format(ind.nt(1), kinematics_mode))

    try:
        check_snap_targets(items_to_snap)
    except Exception as e:
        ok = 'Ok'
        pm.confirmDialog(
            title='Error',
            message='{}\nPlease refer to the Rigging Department.'.format(
                str(e)),
            button=[ok, ],
            defaultButton=ok)
        raise

    return items_to_snap, kinematics_mode
