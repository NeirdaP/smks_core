"""Rig Ik Chain Module."""

# Maya
import maya.cmds as mc

# Pymel
import pymel.core as pm

# Core - Logging
from smks_core.src.smks_utils.logging.constants import SPACE
from smks_core.src.smks_utils.logging import LOGGER

# Core - Maya
from smks_core.src.maya.decorators import undoable

# Core - Maya - Nodes
from smks_core.src.maya.nodes.attributes.add import add_attr
from smks_core.src.maya.nodes.naming.utils import get_base_name

# Core - Maya - Rigging
from smks_core.src.maya.rigging.attributes.reverse import reverse_attributes
from smks_core.src.maya.rigging.create_placed_item import create_placed_item


@undoable
def create_joint_chain_from_curve(n, curve, up_object='', joints_parent='',
                                  radius=1.0):
    """Create an ik joint chain from selected curve with n joints."""
    if n < 1:
        raise RuntimeError("Please provide a positive amount")

    # Print Curve Name
    LOGGER.debug(f'curve: {curve}')

    # Get Base Name
    base_name = get_base_name(curve)
    LOGGER.debug(f'base_name: {base_name}')

    # Get Curve Length
    curve_length = pm.arclen(curve)
    LOGGER.debug(f'curve_length: {curve_length}')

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
            mc.setAttr(f'{ik_jnt}.jo{axis}', k=True)

        jnts.append(ik_jnt)

    return jnts


@undoable
def create_smart_ik_system(joints=[], pattern=None, up_object=None,
                           alt_up_object=None, add_straight_chain=True,
                           switch_duplicate=True, base_name='default_name#'):
    """Create a smart ik system."""
    smart_ik_joints = []
    if not joints and not pattern:
        raise RuntimeError('Unable to run this script without any joints list '
                           'or pattern.')
    elif pattern and not joints:
        joints = mc.ls(pattern, sn=True)

    if not joints:
        raise RuntimeError('Unable to find joints.')

    smart_ik_system_grp = pm.group(empty=True,
                                   name=f'{base_name}_smart_ik_system_grp')
    smart_ik_grp = pm.group(empty=True,
                            name='{base_name}_smart_ik_jnt_grp')
    pm.parent(smart_ik_grp, smart_ik_system_grp)
    straight_jnt_grp = ''
    skin_grp = ''
    if add_straight_chain:
        straight_duplicates = []
        skin_duplicates = []
        straight_jnt_grp = pm.group(empty=True,
                                    name=f'{base_name}_straight_jnt_grp')
        skin_grp = pm.group(empty=True, name=f'{base_name}_skin_grp')
        pm.parent(straight_jnt_grp, skin_grp, smart_ik_system_grp)

    LOGGER.debug(f'joints ({len(joints)}):')

    for i, jnt in enumerate(joints):
        LOGGER.debug(f'{SPACE}- {jnt}')
        n = i + 1
        jnt_duplicate = pm.duplicate(jnt, po=True,
                                     n=f'{base_name}_{n}_smart_jnt')[0]

        pm.parent(jnt_duplicate, smart_ik_grp)
        LOGGER.debug(f'{SPACE * 2}duplicate: {jnt_duplicate}')

        pm.pointConstraint(jnt, jnt_duplicate)
        if i:
            pm.aimConstraint(jnt_duplicate, smart_ik_joints[-1],
                             worldUpType='object', worldUpObject=up_object)
        smart_ik_joints.append(jnt_duplicate)

        if straight_jnt_grp:
            # Straight jnt
            straight_duplicate = pm.duplicate(
                jnt, po=True, n=f'{base_name}_{n}_straight_jnt')[0]
            if i < 1:
                pm.parent(straight_duplicate, straight_jnt_grp)
            else:
                pm.parent(
                    straight_duplicate, straight_duplicates[-1])

            LOGGER.debug(f'{SPACE * 2}straight_duplicate: {straight_duplicate}')
            straight_duplicates.append(straight_duplicate)

            # Skin jnt
            skin_duplicate = pm.duplicate(jnt, po=True,
                                          n=f'{base_name}_{n}_skin')[0]
            if i < 1:
                pm.parent(skin_duplicate, skin_grp)
            else:
                pm.parent(skin_duplicate, skin_duplicates[-1])

            LOGGER.debug(f'{SPACE * 2}skin_duplicate: {skin_duplicate}')
            skin_duplicates.append(skin_duplicate)
    pm.orientConstraint(smart_ik_joints[-2], smart_ik_joints[-1])

    if straight_duplicates:
        for i, jnt in enumerate(straight_duplicates):
            if i:
                LOGGER.debug(f'Setting joint orient to 0, 0, 0 on {jnt}...')
                # mc.setAttr('{}.jo'.format(jnt), 0, 0, 0)
                jnt.jo.set([0, 0, 0])

        if switch_duplicate:
            LOGGER.debug(f'switch_duplicate is {switch_duplicate}...')
            switch_attr = add_attr(smart_ik_system_grp, 'double', 'straight',
                                   min_value=0, max_value=1.0)
            for smart, straight, skin in zip(smart_ik_joints,
                                             straight_duplicates,
                                             skin_duplicates):
                pm.select(cl=True)
                parent_constraint = pm.parentConstraint(straight, smart, skin)
                LOGGER.info(f'parent_constraint: {parent_constraint}')
                weights = pm.parentConstraint(parent_constraint, query=True,
                                              wal=True)
                LOGGER.info(f'weights: {weights}')
                # weight0_attr = '.'.join((parent_constraint, weights[0]))
                # weight1_attr = '.'.join((parent_constraint, weights[1]))
                # attributes.reverse_attributes(weight0_attr, weight1_attr)
                reverse_attributes(*weights)
                LOGGER.debug(f'Connecting {switch_attr} -> {weights[0]}...')
                pm.connectAttr(switch_attr, weights[0])

    return smart_ik_system_grp


@undoable
def create_ik_chain_from_curve(n, curve, up_object='', transform_type='joint',
                               smart=True, radius=1.0):
    """
    Create an n joints Ik Chain from given curve.

    Optional up_object can be specified as well as smart mode and joint
    radius.
    """
    curve = pm.PyNode(curve)
    LOGGER.debug(f'radius: {radius}')
    # curve_shapes = pm.listRelatives(
    #     curve, shapes=True, noIntermediate=True, type='nurbsCurve')
    curve_shape = curve.getShape(noIntermediate=True, type='nurbsCurve')
    # shapes_amount = len(curve_shapes)
    # if shapes_amount > 1:
    #     raise RuntimeError(
    #         'Curve has too much shapes ({})'.format(shapes_amount))
    # curve_shape = curve_shapes[0]

    base_name = get_base_name(curve)
    LOGGER.debug('base_name: {}'.format(base_name))

    # Create Group
    ik_system_grp = mc.group(empty=True, name=f'{base_name}_ik_system_grp')

    # Create Group
    base_ik_system_grp = pm.group(empty=True,
                                  name=f'{base_name}_base_ik_system_grp')
    pm.parent(base_ik_system_grp, ik_system_grp)

    # if curve is periodic
    # if mc.getAttr('{}.form'.format(curve_shape)) and not up_object:
    if curve_shape.form() and not up_object:
        cvs = mc.ls(f'{curve}.cv[*]', sn=True, fl=True)
        up_object = create_placed_item(cvs, transform_type=transform_type,
                                       name=f'{base_name}_up_loc')
    LOGGER.debug(f"Parenting up_object '{up_object}' to ik_system_grp "
                 f"'{ik_system_grp}'...")
    # up_object = mc.parent(up_object, ik_system_grp)[0]
    pm.parent(up_object, ik_system_grp)

    LOGGER.debug(f'pm.objExists(curve): {pm.objExists(curve)}')
    ik_jnts = create_joint_chain_from_curve(n=n, curve=curve,
                                            up_object=up_object,
                                            joints_parent=base_ik_system_grp,
                                            radius=radius)
    LOGGER.info(f'ik_jnts: {ik_jnts}')

    ik_handle = pm.ikHandle(sj=ik_jnts[0], ee=ik_jnts[-1], sol='ikSplineSolver',
                            createCurve=False, curve=curve,
                            name=f'{base_name}_ikHandle')[0]
    LOGGER.info(f"Parenting ik_handle '{ik_handle}' to ik_system_grp "
                f"'{ik_system_grp}'...")
    pm.parent(ik_handle, ik_system_grp)

    pm.makeIdentity(ik_jnts, apply=True)

    if smart:
        # Add smart joints
        smart_ik_system_grp = create_smart_ik_system(joints=ik_jnts,
                                                     up_object=up_object,
                                                     base_name=base_name)
        pm.parent(smart_ik_system_grp, ik_system_grp)
        # mc.setAttr('{}.v'.format(base_ik_system_grp), 0)
        base_ik_system_grp.v.set(False)
    LOGGER.debug('Done')


def connect_scales(pattern):
    """Connect Scales on a pattern-based joints list."""
    joints = mc.ls(pattern, sn=True)

    LOGGER.info(f'joints ({len(joints)}):')
    for jnt in joints:
        mc.connectAttr('stretch_ratio_divide_md.outputX', f'{jnt}.scaleX')


def update_up(pattern, new_up):
    """Update upObject with new_up on a pattern-based aimConstraints list."""
    constraints = mc.ls(pattern, sn=True)
    for constraint in constraints:
        mc.aimConstraint(constraint, e=True, worldUpObject=new_up)
