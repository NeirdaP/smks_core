"""Rig Ik Chain Module."""
import maya.cmds
import logging
from supa.tools.lib.py_tools.rigging import create_placed_item, switch
from supa.tools.lib.py_tools.maya import name, attributes

LOGGER = logging.getLogger('|')
LOGGER.setLevel(logging.INFO)

SPACE = '   '


def create_joint_chain_from_curve(
        n, curve, up_object='', joints_parent='', radius=1.0):
    """Create an ik joint chain from selected curve with n joints."""
    if n < 1:
        LOGGER.error("Please provide a positive amount")
        return False

    maya.cmds.undoInfo(openChunk=True)
    try:
        # Print Curve Name
        logging.debug('curve: {}'.format(curve))

        # Get Base Name
        base_name = name.get_base_name(curve)
        logging.debug('base_name: {}'.format(base_name))

        # Get Curve Length
        curve_length = maya.cmds.arclen(curve)
        logging.debug('curve_length: {}'.format(curve_length))

        # Get Segment Length
        segment_length = curve_length / n

        # Select joints_parent if any was provided, or clear selection
        if joints_parent:
            maya.cmds.select(joints_parent, r=True)
        else:
            maya.cmds.select(cl=True)

        # Create joint chain
        jnts = []
        for i in range(n + 1):
            jnt_name = '_'.join((base_name, str(i + 1), 'jnt'))
            ik_jnt = maya.cmds.joint(
                p=(i * segment_length, 0, 0),
                radius=segment_length * .1, name=jnt_name)
            maya.cmds.setAttr('{}.displayLocalAxis'.format(ik_jnt), True)
            for axis in 'xyz':
                maya.cmds.setAttr('{}.jo{}'.format(ik_jnt, axis), k=True)
            jnts.append(ik_jnt)
    finally:
        maya.cmds.undoInfo(closeChunk=True)

    return jnts


def create_smart_ik_system(
        joints=[], pattern=None, up_object=None, alt_up_object=None,
        add_straight_chain=True, switch_duplicate=True,
        base_name='default_name#'):
    """Create a smart ik system."""
    maya.cmds.undoInfo(openChunk=True)
    try:
        smart_ik_joints = []
        if not joints and not pattern:
            raise RuntimeError(
                'Unable to run this script without any joints list or '
                'pattern.')
        elif pattern and not joints:
            joints = maya.cmds.ls(pattern, sn=True)

        if not joints:
            raise RuntimeError('Unable to find joints.')

        smart_ik_system_grp = maya.cmds.group(
            empty=True, name='{}_smart_ik_system_grp'.format(base_name))
        smart_ik_grp = maya.cmds.group(
            empty=True, name='{}_smart_ik_jnt_grp'.format(base_name))
        maya.cmds.parent(smart_ik_grp, smart_ik_system_grp)
        straight_jnt_grp = ''
        skin_grp = ''
        if add_straight_chain:
            straight_duplicates = []
            skin_duplicates = []
            straight_jnt_grp = maya.cmds.group(
                empty=True, name='{}_straight_jnt_grp'.format(base_name))
            skin_grp = maya.cmds.group(
                empty=True, name='{}_skin_grp'.format(base_name))
            maya.cmds.parent(straight_jnt_grp, skin_grp, smart_ik_system_grp)

        logging.debug('joints ({}):'.format(len(joints)))

        for i, jnt in enumerate(joints):
            logging.debug('{}- {}'.format(SPACE, jnt))
            n = i + 1
            jnt_duplicate = maya.cmds.duplicate(
                jnt, po=True, n='{}_{}_smart_jnt'.format(base_name, n))[0]

            maya.cmds.parent(jnt_duplicate, smart_ik_grp)
            logging.debug('{}duplicate: {}'.format(SPACE * 2, jnt_duplicate))

            maya.cmds.pointConstraint(jnt, jnt_duplicate)
            if i:
                maya.cmds.aimConstraint(
                    jnt_duplicate, smart_ik_joints[-1],
                    worldUpType='object',
                    worldUpObject=up_object)
            smart_ik_joints.append(jnt_duplicate)

            if straight_jnt_grp:
                # Straight jnt
                straight_duplicate = maya.cmds.duplicate(
                    jnt, po=True, n='{}_{}_straight_jnt'.format(
                        base_name, n))[0]
                if i < 1:
                    maya.cmds.parent(straight_duplicate, straight_jnt_grp)
                else:
                    maya.cmds.parent(
                        straight_duplicate, straight_duplicates[-1])

                logging.debug(
                    '{}straight_duplicate: {}'
                    .format(SPACE * 2, straight_duplicate))
                straight_duplicates.append(straight_duplicate)

                # Skin jnt
                skin_duplicate = maya.cmds.duplicate(
                    jnt, po=True, n='{}_{}_skin'.format(base_name, n))[0]
                if i < 1:
                    maya.cmds.parent(skin_duplicate, skin_grp)
                else:
                    maya.cmds.parent(skin_duplicate, skin_duplicates[-1])

                logging.debug(
                    '{}skin_duplicate: {}'.format(SPACE * 2, skin_duplicate))
                skin_duplicates.append(skin_duplicate)
        maya.cmds.orientConstraint(smart_ik_joints[-2], smart_ik_joints[-1])

        if straight_duplicates:
            for i, jnt in enumerate(straight_duplicates):
                if i:
                    logging.debug(
                        'Setting joint orient to 0, 0, 0 on {}...'.format(jnt))
                    maya.cmds.setAttr('{}.jo'.format(jnt), 0, 0, 0)

            if switch_duplicate:
                logging.debug(
                    'switch_duplicate is {}...'.format(switch_duplicate))
                switch_attr = attributes.add_attr(
                    smart_ik_system_grp, 'double', 'straight', min_value=0,
                    max_value=1.0)
                for smart, straight, skin in \
                        zip(
                            smart_ik_joints,
                            straight_duplicates, skin_duplicates):
                    maya.cmds.select(cl=True)
                    parent_constraint = maya.cmds.parentConstraint(
                        straight, smart, skin)[0]
                    weights = maya.cmds.parentConstraint(
                        parent_constraint, query=True, wal=True)
                    weight0_attr = '.'.join((parent_constraint, weights[0]))
                    weight1_attr = '.'.join((parent_constraint, weights[1]))
                    attributes.reverse_attributes(weight0_attr, weight1_attr)
                    logging.debug(
                        'Connecting {} -> {}...'.format(
                            switch_attr, weight0_attr))
                    maya.cmds.connectAttr(switch_attr, weight0_attr)
    finally:
        maya.cmds.undoInfo(closeChunk=True)

    return smart_ik_system_grp


def create_ik_chain_from_curve(n, curve, up_object='', smart=True, radius=1.0):
    """
    Create an n joints Ik Chain from given curve.

    Optionnal up_object can be specified as well as smart mode and joint
    radius.
    """
    maya.cmds.undoInfo(openChunk=True)
    logging.info('radius: {}'.format(radius))
    try:
        curve_shapes = maya.cmds.listRelatives(
            curve, shapes=True, noIntermediate=True)
        shapes_amount = len(curve_shapes)
        if shapes_amount > 1:
            raise RuntimeError(
                'Curve has too much shapes ({})'.format(shapes_amount))
        curve_shape = curve_shapes[0]

        base_name = name.get_base_name(curve)
        logging.debug('base_name: {}'.format(base_name))

        # Create Group
        ik_system_grp = maya.cmds.group(
            empty=True, name='{}_ik_system_grp'.format(base_name))

        # Create Group
        base_ik_system_grp = maya.cmds.group(
            empty=True, name='{}_base_ik_system_grp'.format(base_name))
        maya.cmds.parent(base_ik_system_grp, ik_system_grp)

        # if curve is periodic
        if maya.cmds.getAttr('{}.form'.format(curve_shape)) and not up_object:
            cvs = maya.cmds.ls('{}.cv[*]'.format(curve), sn=True, fl=True)
            up_object = create_placed_item.create_placed_item(
                cvs, name='{}_up_loc'.format(base_name))
        logging.info(
            "Parenting up_object '{}' to ik_system_grp '{}'...".format(
                up_object, ik_system_grp))
        up_object = maya.cmds.parent(up_object, ik_system_grp)[0]

        logging.info('maya.cmds.objExists(curve): {}' .format(
            maya.cmds.objExists(curve)))

        ik_jnts = create_joint_chain_from_curve(
            n=n, curve=curve,
            up_object=up_object,
            joints_parent=base_ik_system_grp,
            radius=radius)
        logging.debug('ik_jnts: {}'.format(ik_jnts))

        ik_handle = maya.cmds.ikHandle(
            sj=ik_jnts[0], ee=ik_jnts[-1], sol='ikSplineSolver',
            createCurve=False, curve=curve, name='{}_ikHandle'.format(
                base_name))[0]
        logging.info(
            "Parenting ik_handle '{}' to ik_system_grp '{}'...".format(
                ik_handle, ik_system_grp))
        maya.cmds.parent(ik_handle, ik_system_grp)

        maya.cmds.makeIdentity(ik_jnts, apply=True)

        if smart:
            # Add smart joints
            smart_ik_system_grp = create_smart_ik_system(
                joints=ik_jnts, up_object=up_object, base_name=base_name)
            maya.cmds.parent(smart_ik_system_grp, ik_system_grp)
            maya.cmds.setAttr('{}.v'.format(base_ik_system_grp), 0)

    finally:
        maya.cmds.undoInfo(closeChunk=True)
    logging.info('Done')


def connect_scales(pattern):
    """Connect Scales on a pattern-based joints list."""
    joints = maya.cmds.ls(pattern, sn=True)

    print 'joints ({}):'.format(len(joints))
    for jnt in joints:
        maya.cmds.connectAttr(
            'stretch_ratio_divide_md.outputX', '{}.scaleX'.format(jnt))


def update_up(pattern, new_up):
    """Update upObject with new_up on a pattern-based aimConstraints list."""
    constraints = maya.cmds.ls(pattern, sn=True)
    for constraint in constraints:
        maya.cmds.aimConstraint(constraint, e=True, worldUpObject=new_up)
