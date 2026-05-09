import pymel.core as pm

# Utils
from smks_core.src.smks_utils.logging.constants import SPACE
from smks_core.src.smks_utils.logging import LOGGER

# Core - Maya
from smks_core.src.maya.core.nodes.builder_utils import create_controller
from smks_core.src.maya.core.nodes.dag.shapes.nurbs_curves.presets import (
    ShapePreset)

# Core - Pymel
from smks_core.src.pymel.core.nodes.attributes.utils import (add_attr,
                                                             add_separator)
from smks_core.src.pymel.core.utils import create_locator, create_pole_vector

from smks_core.src.smks_utils.maths import Vector3

# Local
from . import hps_tools


def ik_fk_blend(ik_jnt, anim_output, jnt):
    """
    Create a blendColor node to help switch between two source transforms to
    drive a third item's transforms.
    """
    ik_switch_attrs = []
    for attr in 'trs':
        blend = pm.createNode('blendColors', n='{}_{}_blend'.format(jnt, attr))
        pm.connectAttr('{}.{}'.format(ik_jnt, attr), blend.color1)
        pm.connectAttr('{}.{}'.format(anim_output, attr), blend.color2)
        pm.connectAttr(blend.output, '{}.{}'.format(jnt, attr), force=True)
        ik_switch_attrs.append(blend.blender)
    return ik_switch_attrs


def create_fk_pv(jnts, base_name):
    """Create a fake pole vector bound to an fk chain."""
    if len(jnts) != 3:
        raise RuntimeError('Please provide 3 joints.')

    # length1 = cmds.getAttr('{}.tx'.format(jnts[1]))
    length1 = jnts[1].tx.get()
    # length2 = cmds.getAttr('{}.tx'.format(jnts[2]))
    length2 = jnts[2].tx.get()
    # scale_factor = cmds.getAttr('{}.radius'.format(jnts[1]))
    scale_factor = jnts[1].radius.get()

    side = None
    if side is None:
        system_grp = hps_tools.get_system_grp('{}_system_grp'.format(base_name))
        raise ValueError('side is {}'.format(side))
    middle_loc = create_locator(core_name='{}_fk_middle'.format(base_name),
                                side=side)
    result = create_pole_vector(core_name='{}_fk'.format(base_name), side=side)
    fk_pv = result.transform
    pm.parent(fk_pv, middle_loc)
    hps_tools.place_like_jnt(middle_loc, jnts[0])
    pt_const = pm.pointConstraint(jnts[0], jnts[2], middle_loc)
    weight_aliases = pm.pointConstraint(pt_const, q=True, wal=True)
    LOGGER.debug('{}weight_aliases:'.format(SPACE * 2))
    for alias, weight in zip(weight_aliases, [abs(length2), abs(length1)]):
        LOGGER.debug('{}- {}: {}'.format(SPACE * 2, alias, weight))
        # cmds.setAttr('{}.{}'.format(pt_const, alias), weight)
        alias.set(weight)

    pm.aimConstraint(
        jnts[1], middle_loc, w=1, aimVector=(1, 0, 0), upVector=(0, 1, 0),
        worldUpType='object', worldUpObject=jnts[0], mo=False)
    pm.parent(middle_loc, system_grp)

    offset = length1 + length2
    # cmds.setAttr('{}.tx'.format(fk_pv), abs(offset))
    fk_pv.tx.set(abs(offset))
    # fk_pv_shape = cmds.listRelatives(fk_pv, s=True)[0]
    fk_pv_shapes = fk_pv.getShapes()
    # cmds.setAttr('{}.localScale'.format(fk_pv_shape), *(scale_factor, ) * 3)
    for shape in fk_pv_shapes:
        shape.localScale.set(*(scale_factor, ) * 3)
    return fk_pv


def create_ik_pv(fk_pv, anim_grp):
    matrix = pm.xform(fk_pv, q=True, ws=True, matrix=True)
    ik_pv_name = fk_pv.replace('fk_', 'ik_')
    # fk_pv_shape = cmds.listRelatives(fk_pv, s=True)[0]
    # scale_factor = cmds.getAttr('{}.lsx'.format(fk_pv_shape))
    scale_factor = fk_pv.getShapes()[0].lsx.get()
    ik_pv = create_controller(ik_pv_name,
                              shape_preset=ShapePreset.SPHERE,
                              shape_direction=Vector3(1, 0, 0),
                              scale=Vector3(*(scale_factor,) * 3))
    null = pm.createNode('transform', n=f'{ik_pv}_null')
    pm.parent(null, anim_grp)
    pm.parent(ik_pv, null)
    pm.xform(null, ws=True, matrix=matrix)
    return ik_pv


def create_ik_switch(side, parent_anim, jnt_switches):
    attr_name = f"fk_ik_{side}"
    if side in parent_anim:
        attr_name = "fk_ik"
    switch_attr = add_attr(
        parent_anim,
        attr_type="double",
        ln=attr_name,
        min_value=0,
        max_value=10)
    mult = pm.createNode(
        'multDoubleLinear', n='{}_{}_ik_fk_mult'.format(side, parent_anim))
    pm.connectAttr(switch_attr, mult.input1)
    mult.input2.set(0.1)
    mult_attr = '{}.output'.format(mult)

    for triple_switches in jnt_switches:
        LOGGER.debug('{}triple_switches: {}'.format(SPACE, triple_switches))
        for jnt_switch in triple_switches:
            LOGGER.debug('{}jnt_switch: {}'.format(SPACE * 2, jnt_switch))
            LOGGER.debug('{}Connecting: {} -> {}'.format(
                SPACE * 3, mult_attr, jnt_switch))
            pm.connectAttr(mult_attr, jnt_switch)
    return switch_attr


# def get_closest_axis(item, ignore_axis=(0, 0, 0), target_world_axis=(0, 0, 1)):
#     """
#     return the axis that is the more aligned with given world_up_axis, that is
#      not ignore_axis.
#     """

#     facing_ratios = xforms.get_facing_ratios(item, target_world_axis)
#     LOGGER.debug('facing_ratios: {}'.format(facing_ratios))

#     up_axis_ratios = []
#     for axis, ratio in zip(ignore_axis, facing_ratios):
#         if axis:
#             up_axis_ratios.append(0)
#         else:
#             up_axis_ratios.append(ratio)
#     LOGGER.debug('up_axis_ratios: {}'.format(up_axis_ratios))

#     abs_ratios = [abs(_) for _ in up_axis_ratios]
#     LOGGER.debug('abs_ratios: {}'.format(abs_ratios))

#     most_facing_value = max(abs_ratios)
#     LOGGER.debug('most_facing_value: {}'.format(most_facing_value))

#     up_axis = []
#     for ratio in up_axis_ratios:
#         if abs(ratio) == most_facing_value:
#             up_axis.append(ratio / abs(ratio))
#         else:
#             up_axis.append(0)
#     LOGGER.debug('up_axis: {}'.format(up_axis))
#     return up_axis


def rig_ik_chain(ik_jnts, ik_pv, base_name):
    root_jnt, middle_jnt, end_jnt = ik_jnts
    LOGGER.debug('root_jnt: {}'.format(root_jnt))
    LOGGER.debug('middle_jnt: {}'.format(middle_jnt))
    LOGGER.debug('end_jnt: {}'.format(end_jnt))

    ik_handle_name = '{}_ik_handle'.format(end_jnt)
    ik_handle, effector = pm.ikHandle(
        solver='ikRPsolver', sj=root_jnt, ee=end_jnt, n=ik_handle_name)
    LOGGER.debug('{}ik_handle: {}'.format(SPACE, ik_handle))

    scale_factor = hps_tools.get_scale_factor(end_jnt)

    anim = create_controller(
        'Cube',
        name='{}_ik'.format(end_jnt),
        suffix='anim',
        direction=(1, 0, 0),
        scale=(scale_factor,) * 3)

    anim_grp = hps_tools.get_system_grp('{}_anim_grp'.format(base_name))

    null = pm.createNode('transform', n='{}_null'.format(anim))
    pm.parent(null, anim_grp)
    pm.parent(anim, null)

    position = pm.xform(end_jnt, q=True, ws=True, t=True)
    pm.xform(null, ws=True, t=position)

    matrix_source = end_jnt
    if 'Foot' in anim:
        matrix_source = null
    # matrix = cmds.xform(matrix_source, q=True, ws=True, matrix=True)
    # cmds.xform(anim, ws=True, matrix=matrix)
    hps_tools.mimic_matrix(matrix_source, anim)

    LOGGER.debug('ik_handle: {}'.format(ik_handle))
    if ik_handle is None:
        raise RuntimeError('No ikHandle')
    LOGGER.debug('anim: {}'.format(anim))
    pm.parent(ik_handle, anim, absolute=True)
    pm.poleVectorConstraint(ik_pv, ik_handle)

    # cmds.setAttr('{}.v'.format(ik_handle), False)
    ik_handle.v.set(False)

    return ik_handle, anim


def rig_ik_hand(hand_jnt, anim):
    # hand_offset = cmds.getAttr('{}.t'.format(hand_jnt))[0]
    hand_offset = hand_jnt.t.get()
    # offset = [a * b for a, b in zip(main_axis, hand_offset)]
    # LOGGER.debug('{}offset: {}'.format(SPACE, offset))

    end_jnt = hps_tools.create_joint('{}_end'.format(hand_jnt))
    hps_tools.place_like_jnt(end_jnt, hand_jnt)
    pm.parent(end_jnt, hand_jnt)
    # cmds.setAttr('{}.t'.format(end_jnt), *hand_offset)
    end_jnt.t.set(hand_offset)
    ik_handle, effector = pm.ikHandle(
        solver='ikSCsolver', sj=hand_jnt, ee=end_jnt, n='{}_ik_handle'.format(
            end_jnt))
    LOGGER.debug('{}ik_handle: {}'.format(SPACE, ik_handle))
    LOGGER.debug('{}effector: {}'.format(SPACE, effector))
    pm.parent(ik_handle, anim, absolute=True)
    # cmds.setAttr('{}.v'.format(ik_handle), False)
    ik_handle.v.set(False)


def connect_foot_roll_bank(
        foot_roll, foot_bank, heel_rf, ball_rf, in_rf, out_rf, base_name):
    settings = {
        foot_roll: (
            ('colorIfTrue', heel_rf, 'x'), ('colorIfFalse', ball_rf, 'z')
        ),
        foot_bank: (
            ('colorIfTrue', out_rf, 'z'), ('colorIfFalse', in_rf, 'z')
        ),
    }
    for attr, attr_settings in settings.items():
        attr_name = attr.split('.')[-1]
        for src, rf, dest in attr_settings:
            if 'True' in src:
                dest_name = 'pos'
            elif 'False' in src:
                dest_name = 'neg'
            core_name = '_'.join([base_name, dest_name, attr_name])
            cnd = pm.createNode('condition', n='{}_cnd'.format(core_name))
            # cmds.setAttr('{}.operation'.format(cnd), 2)
            cnd.operation.set(2)
            # cmds.setAttr('{}.colorIfFalse'.format(cnd), 0, 0, 0)
            cnd.colorIfFalse.set(0, 0, 0)
            mult = pm.createNode(
                'multDoubleLinear', n='{}_cnd'.format(core_name))
            pm.connectAttr(attr, cnd.firstTerm)
            pm.connectAttr(attr, '{}.{}R'.format(cnd, src))
            pm.connectAttr(cnd.outColorR, mult.input1)

            mult.input2.set(
                1 if attr == foot_bank and 'Right' in base_name else -1)
            # else:
            #     # cmds.setAttr('{}.input2'.format(mult), -1)
            #     mult.input2.set(-1)
            pm.connectAttr(mult.output, '{}.r{}'.format(rf, dest))


def rig_ik_foot(foot_ik_jnts, ik_handle, anim):
    for jnt in foot_ik_jnts:
        if not jnt:
            raise RuntimeError("foot_ik_jnt '{}' is empty.".format(jnt))
        if not pm.objExists(jnt):
            raise RuntimeError("foot_ik_jnt '{}' does not exist.".format(jnt))
    LOGGER.debug('foot_ik_jnts: {}'.format(SPACE, foot_ik_jnts))
    foot_jnt, toes_jnt, end_jnt = foot_ik_jnts
    LOGGER.debug('{}foot_jnt: {}'.format(SPACE, foot_jnt))
    LOGGER.debug('{}toes_jnt: {}'.format(SPACE, toes_jnt))
    LOGGER.debug('{}end_jnt: {}'.format(SPACE, end_jnt))

    base_name = foot_jnt.shortName().replace('_ik_jnt', '')

    # Create Ik Handles
    toes_ik_handle, toes_effector = pm.ikHandle(
        solver='ikSCsolver', sj=foot_jnt, ee=toes_jnt, n='{}_ik_handle'.format(
            toes_jnt))
    end_ik_handle, end_effector = pm.ikHandle(
        solver='ikSCsolver', sj=toes_jnt, ee=end_jnt, n='{}_ik_handle'.format(
            end_jnt))
    LOGGER.debug('{}toes_ik_handle: {}'.format(SPACE, toes_ik_handle))
    LOGGER.debug('{}toes_effector: {}'.format(SPACE, toes_effector))
    LOGGER.debug('{}end_ik_handle: {}'.format(SPACE, end_ik_handle))
    LOGGER.debug('{}end_effector: {}'.format(SPACE, end_effector))

    # Set Handles Visibility
    for handle in (ik_handle, toes_ik_handle, end_ik_handle):
        # cmds.setAttr('{}.v'.format(handle), False)
        handle.v.set(False)

    # Create Reverse Foot Joints
    rf_jnts = []
    for jnt in (foot_jnt, toes_jnt, end_jnt):
        rf_jnt = hps_tools.create_joint('{}_rf'.format(jnt))
        hps_tools.mimic_matrix(jnt, rf_jnt)
        pm.makeIdentity(rf_jnt, apply=True)
        rf_jnts.append(rf_jnt)
    foot_rf, toes_rf, end_rf = rf_jnts

    ball_rf = pm.duplicate(
        toes_rf, n=toes_rf.replace('ToeBase', 'FootBall'), po=True)[0]

    # Create ground joints
    rf_jnts = []
    rf_inv_jnts = []
    for name in ('Swing', 'Heel', 'In', 'Out'):
        rf_jnt = hps_tools.create_joint('{}{}_rf'.format(foot_jnt, name))
        rf_inv_jnt = hps_tools.create_joint('{}{}_inv_rf'.format(
            foot_jnt, name))
        pm.parent(rf_inv_jnt, rf_jnt, r=True)
        # cmds.setAttr('{}.jox'.format(rf_jnt), 180)
        rf_inv_jnts.append(rf_inv_jnt)
        rf_jnts.append(rf_jnt)
    swing_rf, heel_rf, in_rf, out_rf = rf_jnts
    swing_inv_rf, heel_inv_rf, in_inv_rf, out_inv_rf = rf_inv_jnts
    # Place Heel
    position = pm.xform(foot_jnt, q=True, ws=True, t=True)
    pm.xform(heel_rf, ws=True, t=(position[0], 0, position[2]))
    pm.parent(heel_rf, anim)

    # Place Swing
    position = pm.xform(toes_jnt, q=True, ws=True, t=True)
    pm.xform(swing_rf, ws=True, t=(position[0], 0, position[2]))

    pm.parent(swing_rf, heel_inv_rf)

    # Place In
    pm.parent(in_rf, swing_inv_rf, r=True)

    # Place Out
    pm.parent(out_rf, swing_inv_rf, r=True)
    pm.parent(out_rf, in_inv_rf)

    pm.parent(end_rf, out_inv_rf)

    pm.parent(toes_rf, end_rf, absolute=True)
    pm.parent(ball_rf, end_rf, absolute=True)
    pm.parent(foot_rf, ball_rf, absolute=True)

    pm.parent(ik_handle, foot_rf, absolute=True)
    pm.parent(toes_ik_handle, ball_rf, absolute=True)
    pm.parent(end_ik_handle, toes_rf, absolute=True)
    # end_rf = cmds.parent(end_rf, anim, absolute=True)[0]

    # Create Reverse Foot Attributes
    add_separator(anim, 'foot_ctrls')
    attrs = []
    connections = (
        ('foot_roll', None, 'rz'),
        ('foot_swing', None, 'ry'),
        ('foot_bank', None, ''),
        ('toe_tip', end_rf, 'rz'),
        ('toe_flex', toes_rf, 'rz'),
        ('toe_bend', toes_rf, 'ry'),
        ('toe_twist', toes_rf, 'rx'),

    )
    for attr_name, rf, dest_attr in connections:
        attr = add_attr(anim, attr_type='double', ln=attr_name,
                        min_value=-180, max_value=180)
        attrs.append(attr)
        if rf:
            pm.connectAttr(attr, '{}.{}'.format(rf, dest_attr))
    foot_roll, foot_swing, foot_bank = attrs[:3]
    toe_tip, toe_flex, toe_bend, toe_swing = attrs[3:]

    if 'Left' in base_name:
        pm.connectAttr(foot_swing, swing_rf.ry)
    else:
        mult = pm.createNode(
            'multDoubleLinear',
            n='{}_swing_inv_mult'.format(base_name))
        pm.connectAttr(foot_swing, '{}.input1'.format(mult))
        # cmds.setAttr('{}.input2'.format(mult), -1)
        mult.input2.set(-1)
        pm.connectAttr(mult.output, swing_rf.ry)

    connect_foot_roll_bank(
        foot_roll, foot_bank, heel_rf, ball_rf, in_rf, out_rf, base_name)

    settings = (
        ['heel_offset', heel_rf, heel_inv_rf, 'z'],
        ['in_offset', in_rf, in_inv_rf, 'x'],
        ['out_offset', out_rf, out_inv_rf, 'x'])
    # anim_null = cmds.listRelatives(anim, p=True)[0]
    anim_null = anim.getParent()
    add_separator(anim_null, 'reverse_foot_settings')
    for attr_name, rf, inv_rf, axis in settings:
        attr = add_attr(anim_null, attr_type='double', ln=attr_name)
        pm.connectAttr(attr, '{}.t{}'.format(rf, axis))
        mult = pm.createNode('multDoubleLinear', n='{}_mult'.format(inv_rf))
        pm.connectAttr(attr, mult.input1)
        # cmds.setAttr('{}.input2'.format(mult), -1)
        mult.input2.set(-1)
        pm.connectAttr(mult.output, '{}.t{}'.format(inv_rf, axis))
        attrs.append(attr)
