"""Rig Ik Chain Module."""
import maya.cmds as mc
import pymel.core as pm
import smks_core.utils.maya.attributes.add
from smks_core.logging import LOGGER, SPACE
from smks_core.rigging import create_placed_item
from smks_core.rigging import attributes as rig_attributes
from smks_core.utils.maya import decorators
from smks_core.utils.maya import naming
from smks_core.utils.maya import attributes


@decorators.undoable
def create_joint_chain_from_curve(
        n, curve, up_object='', joints_parent='', radius=1.0):
    """Create an ik joint chain from selected curve with n joints."""
    if n < 1:
        raise RuntimeError("Please provide a positive amount")

    # Print Curve Name
    LOGGER.debug('curve: {}'.format(curve))

    # Get Base Name
    base_name = naming.get_base_name(curve)
    LOGGER.debug('base_name: {}'.format(base_name))

    # Get Curve Length
    curve_length = pm.arclen(curve)
    LOGGER.debug('curve_length: {}'.format(curve_length))

    # Get Segment Length
    segment_length = curve_length / n

    # Select joints_parent if any was provided, or clear selection
    if joints_parent:
        # mc.select(joints_parent, r=True)
        joints_parent.select(replace=True)
    else:
        pm.select(cl=True)

    # Create joint chain
    jnts = []
    for i in range(n + 1):
        jnt_name = '_'.join((base_name, str(i + 1), 'jnt'))
        ik_jnt = pm.joint(
            p=(i * segment_length, 0, 0),
            radius=segment_length * .1, name=jnt_name)
        # mc.setAttr('{}.displayLocalAxis'.format(ik_jnt), True)
        ik_jnt.displayLocalAxis.set(True)
        for axis in 'xyz':
            mc.setAttr('{}.jo{}'.format(str(ik_jnt), axis), k=True)

        jnts.append(ik_jnt)

    return jnts


@decorators.undoable
def create_smart_ik_system(
        joints=[], pattern=None, up_object=None, alt_up_object=None,
        add_straight_chain=True, switch_duplicate=True,
        base_name='default_name#'):
    """Create a smart ik system."""
    smart_ik_joints = []
    if not joints and not pattern:
        raise RuntimeError(
            'Unable to run this script without any joints list or '
            'pattern.')
    elif pattern and not joints:
        joints = mc.ls(pattern, sn=True)

    if not joints:
        raise RuntimeError('Unable to find joints.')

    smart_ik_system_grp = pm.group(
        empty=True, name='{}_smart_ik_system_grp'.format(base_name))
    smart_ik_grp = pm.group(
        empty=True, name='{}_smart_ik_jnt_grp'.format(base_name))
    pm.parent(smart_ik_grp, smart_ik_system_grp)
    straight_jnt_grp = ''
    skin_grp = ''
    if add_straight_chain:
        straight_duplicates = []
        skin_duplicates = []
        straight_jnt_grp = pm.group(
            empty=True, name='{}_straight_jnt_grp'.format(base_name))
        skin_grp = pm.group(
            empty=True, name='{}_skin_grp'.format(base_name))
        pm.parent(straight_jnt_grp, skin_grp, smart_ik_system_grp)

    LOGGER.debug('joints ({}):'.format(len(joints)))

    for i, jnt in enumerate(joints):
        LOGGER.debug('{}- {}'.format(SPACE, jnt))
        n = i + 1
        jnt_duplicate = pm.duplicate(
            jnt, po=True, n='{}_{}_smart_jnt'.format(base_name, n))[0]

        pm.parent(jnt_duplicate, smart_ik_grp)
        LOGGER.debug('{}duplicate: {}'.format(SPACE * 2, jnt_duplicate))

        pm.pointConstraint(jnt, jnt_duplicate)
        if i:
            pm.aimConstraint(
                jnt_duplicate, smart_ik_joints[-1],
                worldUpType='object',
                worldUpObject=up_object)
        smart_ik_joints.append(jnt_duplicate)

        if straight_jnt_grp:
            # Straight jnt
            straight_duplicate = pm.duplicate(
                jnt, po=True, n='{}_{}_straight_jnt'.format(
                    base_name, n))[0]
            if i < 1:
                pm.parent(straight_duplicate, straight_jnt_grp)
            else:
                pm.parent(
                    straight_duplicate, straight_duplicates[-1])

            LOGGER.debug(
                '{}straight_duplicate: {}'
                .format(SPACE * 2, straight_duplicate))
            straight_duplicates.append(straight_duplicate)

            # Skin jnt
            skin_duplicate = pm.duplicate(
                jnt, po=True, n='{}_{}_skin'.format(base_name, n))[0]
            if i < 1:
                pm.parent(skin_duplicate, skin_grp)
            else:
                pm.parent(skin_duplicate, skin_duplicates[-1])

            LOGGER.debug(
                '{}skin_duplicate: {}'.format(SPACE * 2, skin_duplicate))
            skin_duplicates.append(skin_duplicate)
    pm.orientConstraint(smart_ik_joints[-2], smart_ik_joints[-1])

    if straight_duplicates:
        for i, jnt in enumerate(straight_duplicates):
            if i:
                LOGGER.debug(
                    'Setting joint orient to 0, 0, 0 on {}...'.format(jnt))
                # mc.setAttr('{}.jo'.format(jnt), 0, 0, 0)
                jnt.jo.set([0, 0, 0])

        if switch_duplicate:
            LOGGER.debug(
                'switch_duplicate is {}...'.format(switch_duplicate))
            switch_attr = smks_core.utils.maya.attributes.add.add_attr(
                smart_ik_system_grp, 'double', 'straight', min_value=0,
                max_value=1.0)
            for smart, straight, skin in \
                    zip(
                        smart_ik_joints,
                        straight_duplicates, skin_duplicates):
                pm.select(cl=True)
                parent_constraint = pm.parentConstraint(straight, smart, skin)
                LOGGER.info('parent_constraint: {}'.format(parent_constraint))
                weights = pm.parentConstraint(
                    parent_constraint, query=True, wal=True)
                LOGGER.info('weights: {}'.format(weights))
                # weight0_attr = '.'.join((parent_constraint, weights[0]))
                # weight1_attr = '.'.join((parent_constraint, weights[1]))
                # attributes.reverse_attributes(weight0_attr, weight1_attr)
                rig_attributes.reverse_attributes(*weights)
                LOGGER.debug('Connecting {} -> {}...'.format(
                    switch_attr, weights[0]))
                pm.connectAttr(switch_attr, weights[0])

    return smart_ik_system_grp


@decorators.undoable
def create_ik_chain_from_curve(
        n, curve, up_object='', transform_type='joint', smart=True,
        radius=1.0):
    """
    Create an n joints Ik Chain from given curve.

    Optionnal up_object can be specified as well as smart mode and joint
    radius.
    """
    curve = pm.PyNode(curve)
    LOGGER.debug('radius: {}'.format(radius))
    # curve_shapes = pm.listRelatives(
    #     curve, shapes=True, noIntermediate=True, type='nurbsCurve')
    curve_shape = curve.getShape(noIntermediate=True, type='nurbsCurve')
    # shapes_amount = len(curve_shapes)
    # if shapes_amount > 1:
    #     raise RuntimeError(
    #         'Curve has too much shapes ({})'.format(shapes_amount))
    # curve_shape = curve_shapes[0]

    base_name = naming.get_base_name(curve)
    LOGGER.debug('base_name: {}'.format(base_name))

    # Create Group
    ik_system_grp = mc.group(
        empty=True, name='{}_ik_system_grp'.format(base_name))

    # Create Group
    base_ik_system_grp = pm.group(
        empty=True, name='{}_base_ik_system_grp'.format(base_name))
    pm.parent(base_ik_system_grp, ik_system_grp)

    # if curve is periodic
    # if mc.getAttr('{}.form'.format(curve_shape)) and not up_object:
    if curve_shape.form() and not up_object:
        cvs = mc.ls('{}.cv[*]'.format(curve), sn=True, fl=True)
        up_object = create_placed_item.create_placed_item(
            cvs, transform_type=transform_type,
            name='{}_up_loc'.format(base_name))
    LOGGER.debug(
        "Parenting up_object '{}' to ik_system_grp '{}'...".format(
            up_object, ik_system_grp))
    # up_object = mc.parent(up_object, ik_system_grp)[0]
    pm.parent(up_object, ik_system_grp)[0]

    LOGGER.debug('pm.objExists(curve): {}' .format(pm.objExists(curve)))
    ik_jnts = create_joint_chain_from_curve(
        n=n, curve=curve,
        up_object=up_object,
        joints_parent=base_ik_system_grp,
        radius=radius)
    LOGGER.info('ik_jnts: {}'.format(ik_jnts))

    ik_handle = pm.ikHandle(
        sj=ik_jnts[0], ee=ik_jnts[-1], sol='ikSplineSolver',
        createCurve=False, curve=curve, name='{}_ikHandle'.format(
            base_name))[0]
    LOGGER.info(
        "Parenting ik_handle '{}' to ik_system_grp '{}'...".format(
            ik_handle, ik_system_grp))
    pm.parent(ik_handle, ik_system_grp)

    pm.makeIdentity(ik_jnts, apply=True)

    if smart:
        # Add smart joints
        smart_ik_system_grp = create_smart_ik_system(
            joints=ik_jnts, up_object=up_object, base_name=base_name)
        pm.parent(smart_ik_system_grp, ik_system_grp)
        # mc.setAttr('{}.v'.format(base_ik_system_grp), 0)
        base_ik_system_grp.v.set(False)
    LOGGER.debug('Done')


def connect_scales(pattern):
    """Connect Scales on a pattern-based joints list."""
    joints = mc.ls(pattern, sn=True)

    LOGGER.info('joints ({}):'.format(len(joints)))
    for jnt in joints:
        mc.connectAttr(
            'stretch_ratio_divide_md.outputX', '{}.scaleX'.format(jnt))


def update_up(pattern, new_up):
    """Update upObject with new_up on a pattern-based aimConstraints list."""
    constraints = mc.ls(pattern, sn=True)
    for constraint in constraints:
        mc.aimConstraint(constraint, e=True, worldUpObject=new_up)
