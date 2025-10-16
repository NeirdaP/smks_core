import maya.cmds as mc
from six import string_types
import pymel.core as pm

from smks_core.src.headless.linguistics.english.tools import print_list
from smks_core.src.logging.singletons import LOGGER
from smks_core.src.maya.decorators import undoable
from smks_core.src.maya.nodes.attributes.add import add_attr
from smks_core.src.maya.nodes.attributes.connections import (
    get_output_connections, connect_attributes)
from smks_core.src.maya.nodes.constraints.tools.pymel import create_constraint
from smks_core.src.maya.nodes.dg.operation_nodes import (
    create_add_double_linear)
from smks_core.src.maya.pymel.virtual_instances.get import get_pymel_item
from smks_core.src.maya.rigging.attributes.proxy import add_proxy_attributes
from smks_core.src.maya.rigging.automonk.lib import PROP_OFFSET_ANIM
from smks_core.src.maya.rigging.automonk.tools import (set_limits,
                                                       set_snap_target)


def shoulder(side):
    LOGGER.info('Running shoulder({}) patch...'.format(side))
    # Fix shoulder twist
    first_ribbon_null = '{}_arm_ribbon1_first_anim_null'.format(side)
    clavicle_anim = '{}_clavicle_anim'.format(side)
    arm1_jnt = '{}_arm_1_ribbonJnt'.format(side)
    arm2_jnt = '{}_arm_2_ribbonJnt'.format(side)
    mc.delete('{}_parentConstraint1'.format(first_ribbon_null))

    up_null = mc.duplicate(
        first_ribbon_null, po=True, n='{}_arm_fix_up_null'.format(side))[0]
    sign = 1
    if side == 'r':
        sign = -1
    value = 15 * sign
    # mc.setAttr('{}.ty'.format(up_null), value)
    mc.move(0, 0, value, up_null, r=True, os=True, wd=True,)
    mc.parent(up_null, clavicle_anim)
    mc.aimConstraint(
        arm2_jnt, first_ribbon_null, aimVector=(sign, 0, 0),
        upVector=(0, 0, sign), worldUpType="object", worldUpObject=up_null)
    mc.pointConstraint(arm1_jnt, first_ribbon_null)


# def hand(side):
#     LOGGER.info('Running hand({}) patch...'.format(side))
#     # Reparent Arm3 underneath Hand
#     hand_null = '{}_hand_fk_anim_null'.format(side)
#     arm2_anim = '{}_arm_2_fk_anim'.format(side)
#     arm3_null = '{}_arm_3_fk_anim_null'.format(side)
#     arm3_anim = '{}_arm_3_fk_anim'.format(side)
#     hand_anim = '{}_hand_fk_anim'.format(side)

#     mc.parent(hand_null, arm2_anim)
#     mc.parent(arm3_null, hand_anim)
#     for item in (arm3_null, arm3_anim):
#         for channel in ('t', 'r', 's'):
#             for axis in ('x', 'y', 'z'):
#                 mc.setAttr(
#                     '{}.{}{}'.format(item, channel, axis), lock=True)
#         mc.setAttr('{}.v'.format(item), 0, lock=True)


def hand():
    """
    Lock every keyable attr on a list of specific controllers and hide them
    """
    for side in 'lr':
        for limb in 'arm', 'leg':
            controllers = pm.ls(
                '{}_{}_3_fk_anim'.format(side, limb), type='transform')
            anim_set = pm.ls(
                '{}_{}_anim_set'.format(side, limb), type='objectSet')[0]
            joints = pm.ls(
                '{}_{}_3_skin'.format(side, limb), type='joint')

            if limb == 'arm':
                child_limb = 'hand'
                mc.parent(
                    '{}_{}_fk_anim_null'.format(side, child_limb),
                    '{}_{}_2_fk_anim'.format(side, limb))
                mc.parent(
                    '{}_{}_3_fk_anim_null'.format(side, limb),
                    '{}_{}_fk_anim'.format(side, child_limb))

            LOGGER.info('anim_set: {}'.format(anim_set))
            for item in controllers + joints:
                keyable_attrs = pm.listAttr(controllers, k=True)
                for attr in keyable_attrs:
                    pymel_attr = pm.Attribute('{}.{}'.format(item, attr))
                    pymel_attr.set(lock=True)
                for shape in item.getShapes():
                    shape.v.set(False)
                pm.sets(anim_set, rm=item)
                if '_anim' in item.nodeName():
                    pm.rename(item, item.nodeName().replace(
                        '_anim', '_ctrl_crv'))
                elif '_skin' in item.nodeName():
                    pm.rename(item, item.nodeName().replace('_skin', '_jnt'))


def neck():
    LOGGER.info('Running neck() patch...')
    # Reparent Arm3 underneath Hand
    head_anim_null = 'c_head_anim_jnt_null'
    neck1_anim = 'c_neck_1_anim'
    neck2_null = 'c_neck_2_anim_jnt_null'
    neck2_anim = 'c_neck_2_anim'
    head_anim = 'c_head_anim'

    mc.parent(head_anim_null, neck1_anim)
    mc.parent(neck2_null, head_anim)
    for item in (neck2_null, neck2_anim):
        for channel in ('t', 'r', 's'):
            for axis in ('x', 'y', 'z'):
                mc.setAttr(
                    '{}.{}{}'.format(item, channel, axis), lock=True)
        mc.setAttr('{}.v'.format(item), 0, lock=True)


def eyes():
    """
    Disconnect head_anim.scale from eye_aim_jnt.inverscale to avoid
    eye scale bug when scaling the head controller.
    """
    LOGGER.info('Running eyes() patch...')
    aim_jnts = mc.ls('?_eye_aim_jnt', type='transform')

    for jnt in aim_jnts:
        src = 'c_head_anim.scale'
        dest = '{}.inverseScale'.format(jnt)
        print(('Diconnecting {} from {}...'.format(src, dest)))
        mc.disconnectAttr(src, dest)


def remove_attributes_by_type(attributes_list, attribute_type):
    del_index = []
    for i, attr in enumerate(attributes_list):
        if not isinstance(attr, pm.Attribute):
            raise TypeError('Expected attribute of type {}, got {}.'.format(
                pm.Attribute, type(attr)))
        if attr.type() == attribute_type:
            del_index.append(i)

    for index in del_index:
        del(attributes_list[index])
    return attributes_list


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

    if not isinstance(item_name, string_types):
        raise TypeError('Expected {}, got {}'.format(string_types, type(item_name)))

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


def create_super_master_from_offset_anim(offset_anim):
    """."""
    short_name = offset_anim.split('|')[-1]
    super_master = mc.spaceLocator(p=[0, 0, 0],
                                   name=f'{short_name}_super_master')[0]
    matrix = mc.xform(offset_anim, q=True, ws=True, matrix=True)
    mc.xform(super_master, ws=True, matrix=matrix)
    return super_master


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


@undoable
def all_limits():
    for side in 'lr':
        for limb in ('arm', 'leg'):
            try:
                controller = pm.PyNode('{}_{}_2_fk_anim'.format(side, limb))
                LOGGER.debug('Patching {} limits...'.format(controller))
                set_limits(controller)
            except Exception as e:
                LOGGER.error('An exception occurred during '
                             'patch.all_limits() function ({})'.format(str(e)))


def prop_offset():
    LOGGER.debug('Patching propOffset...')
    ref_matrix = pm.xform(PROP_OFFSET_ANIM, q=True, ws=True, matrix=True)
    prop_parents = pm.ls('*propOffset*parent')
    for prop_parent in prop_parents:
        pm.xform(prop_parent, ws=True, matrix=ref_matrix)
    LOGGER.debug('Patch propOffset Done.')


def hand_jnt_shape(hand_jnt='l_hand_jnt'):
    """
    function that creates a shiftedCube as shape of the body Template hand
    joint
    """
    hand_jnt = get_pymel_item(hand_jnt)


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
