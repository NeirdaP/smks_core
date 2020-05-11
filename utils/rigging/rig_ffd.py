"""Rig Ffd Module."""
import logging
import pprint
import maya.cmds as mc
from supa.tools.lib.py_tools.maya import axes, shapes as maya_shapes
from . import create_placed_item, display, lib, rig_tools

SPACE = ' ' * 4


def get_sided_points_from_ffd(lattice_transform, axis=(1, 0, 0)):
    """Return a dict with 3 side keys 'l', 'r' and 'c' including points."""
    mc.undoInfo(openChunk=True)
    try:

        logging.debug("lattice_transform: {}".format(lattice_transform))
        logging.debug("axis: {}".format(axis))

        lattice_shapes = mc.listRelatives(
            lattice_transform,
            shapes=True,
            type='lattice',
            noIntermediate=True)
        if not lattice_shapes:
            raise RuntimeError(
                "No shape could be found from lattice_transform '{}'".format(
                    lattice_transform))
        if len(lattice_shapes) > 1:
            raise RuntimeError(
                "More than one shape has been found from lattice_transform "
                "'{}'".format(lattice_transform))

        logging.debug("lattice_shapes ({}):".format(len(lattice_shapes)))
        points = {}
        for side in 'lrc':
            points[side] = []
        for shape in lattice_shapes:
            logging.debug('{}- {}'.format(SPACE, shape))
            # Get lattice points
            lattice_points = maya_shapes.get_atomic_components([shape])
            if lattice_points:
                logging.debug(
                    "{}lattice_points ({}): {}".format(
                        SPACE * 2, len(lattice_points), lattice_points))
                for lattice_point in lattice_points:
                    logging.debug('{}{}'.format(SPACE * 3, lattice_point))
            ffd_relatives = set(
                mc.listConnections(lattice_shapes, type='ffd'))
            ffd_relatives = list(ffd_relatives)
            logging.debug('ffd_relatives: {}'.format(ffd_relatives))

            divisions = []
            for channel in 'stu':
                divisions.append(
                    mc.getAttr('{}.{}Divisions'.format(shape, channel)))
            logging.debug("divisions: {}:".format(divisions))

            # Get Axis Index and Half
            axis_index = 0
            half = 0
            rest = 0
            divisions_amount = 0
            left_half_pattern = ''
            right_half_pattern = ''
            for i, ax in enumerate(axis):
                if ax:
                    divisions_amount = divisions[i]
                    logging.debug('divisions_amount: {}'.format(
                        divisions_amount))

                    half = divisions_amount / 2
                    logging.debug('half: {}'.format(half))

                    rest = divisions_amount % 2
                    logging.debug('rest: {}'.format(rest))

                    half_amount = float(divisions_amount - rest) / 2
                    logging.debug('half_amount: {}'.format(half_amount))

                    first_half_pattern = '[0:{}]'.format(half - rest)
                    last_half_pattern = '[{}:{}]'.format(
                        half + rest, divisions_amount)

                    axis_index = i

                    if ax < 0:
                        left_half_pattern = first_half_pattern
                        right_half_pattern = last_half_pattern
                    elif ax > 0:
                        left_half_pattern = last_half_pattern
                        right_half_pattern = first_half_pattern
            logging.debug('axis_index: {}'.format(axis_index))

            settings = (
                (left_half_pattern, 'l'),
                (right_half_pattern, 'r'),
            )
            # Get Axis Pattern
            left_points = []
            right_points = []
            for side_pattern, side_prefix in settings:
                logging.debug('{}side: {}'.format(SPACE, side_prefix))
                axis_pattern = ''
                for i, value in enumerate('***'):
                    if i == axis_index:
                        axis_pattern += side_pattern
                    else:
                        axis_pattern += '[{}]'.format(value)
                logging.debug('{}axis_pattern: {}'.format(
                    SPACE * 2, axis_pattern))

                half_pattern = ('{}.pt{}'.format(shape, axis_pattern))
                logging.debug('{}half_pattern: {}'.format(
                    SPACE * 2, half_pattern))

                logging.debug(
                    '{}mc.ls({}, r=True)'.format(
                        SPACE * 2, half_pattern))
                side_points = mc.ls(half_pattern, flatten=True)
                if not side_points:
                    raise RuntimeError(
                        'Unable to find side_points from pattern.')
                logging.debug('{}side_points:'.format(SPACE * 2))
                for point in side_points:
                    logging.debug('{}{}'.format(SPACE * 3, point))
                if side_prefix == 'l':
                    left_points = list(side_points)
                elif side_prefix == 'r':
                    right_points = list(side_points)

            logging.debug('left_points:')
            for point in left_points:
                logging.debug('{}{}'.format(SPACE, point))

            logging.debug('right_points:')
            for point in right_points:
                logging.debug('{}{}'.format(SPACE, point))

            for point in lattice_points:
                if point in left_points:
                    points['l'].append(point)
                elif point in right_points:
                    points['r'].append(point)
                else:
                    points['c'].append(point)

    finally:
        mc.undoInfo(closeChunk=True)

    return points


def create_sided_joints_from_ffd(
        lattice_transform, axis=lib.DEFAULT_DIRECTION, base_name=''):
    """Create joints with side prefixe from given lattice and axis."""
    mc.undoInfo(openChunk=True)
    try:
        lattice_points = get_sided_points_from_ffd(
            lattice_transform, axis=axis)

        # Create sided joints
        sided_joints = {}

        # Create Root joint ---------------------------------------------------
        center_points = lattice_points.get('c')
        logging.debug('center_points')

        lattice_transform_short = lattice_transform.split('|')[-1]

        core_name = lattice_transform_short
        if base_name:
            core_name = base_name

        orientation = mc.xform(lattice_transform, q=True, ws=True, ro=True)
        root_joint = create_placed_item.create_placed_item(
            center_points, transform_type='joint', aim=[], up=[],
            local_axis=True, name='c_{}_root_jnt'.format(core_name), suffix='')
        mc.xform(root_joint, ws=True, ro=orientation)
        sided_joints['root'] = root_joint
        # ---------------------------------------------------------------------

        c_count = 0
        l_count = 0
        r_count = 0

        sided_joints['l'] = []
        sided_joints['c'] = []
        sided_joints['r'] = []
        for side_prefix, points in lattice_points.iteritems():
            count = ''
            for point in points:
                logging.debug('{}point: {}'.format(SPACE, point))
                if side_prefix == 'l':
                    l_count += 1
                    count = str(l_count)
                elif side_prefix == 'r':
                    r_count += 1
                    count = str(r_count)
                else:
                    c_count += 1
                    count = str(c_count)

                logging.debug('{}side_prefix: {}'.format(
                    SPACE * 2, side_prefix))
                logging.debug('{}count: {}'.format(SPACE * 2, count))

                position = mc.xform(point, q=True, ws=True, t=True)
                orientation = mc.xform(
                    lattice_transform, q=True, ws=True, ro=True)
                mc.select(cl=True)
                joint = mc.joint(
                    p=position,
                    name='_'.join((side_prefix, core_name, count, 'skin')))
                mc.xform(joint, ro=orientation, ws=True)
                axes.show_local_axes(joint)
                sided_joints[side_prefix].append(joint)

        pprint.pprint(sided_joints)

    finally:
        mc.undoInfo(closeChunk=True)

    return sided_joints


def joints_from_ffd(
        lattice_transform,
        axis=lib.DEFAULT_DIRECTION,
        add_nulls=True,
        auto_skin=True,
        base_name=''):
    """
    Joints from Ffd.

    Create one joint per lattice point and optionnally skin the Lattice with
    them.
    """
    mc.undoInfo(openChunk=True)
    try:
        # Create Sided Joints -------------------------------------------------
        sided_joints = create_sided_joints_from_ffd(
            lattice_transform, axis=axis, base_name=base_name)

        # Get root
        root_joint = sided_joints.get('root')
        root_matrix = mc.xform(root_joint, q=True, ws=True, matrix=True)
        if add_nulls:
            root_null, root_joint = rig_tools.add_null(root_joint)
            logging.debug('root_null: {}'.format(root_null))
        del sided_joints['root']

        # Create Null and parent Groups for the Joints ------------------------
        for side_prefix, joints in sided_joints.iteritems():
            nulls = []
            if add_nulls:
                for joint in joints:
                    null, joint = rig_tools.add_null(joint)
                    nulls.append(null)

            lattice_transform_short = lattice_transform.split('|')[-1]
            parent_name = '_'.join(
                (side_prefix, lattice_transform_short, 'skin', 'grp'))
            if not mc.objExists(parent_name):
                parent_group = mc.createNode('transform', name=parent_name)
                mc.xform(parent_group, ws=True, matrix=root_matrix)
                mc.parent(parent_group, root_joint)
            else:
                parent_group = parent_name

            if nulls:
                mc.parent(nulls, parent_group)
            else:
                mc.parent(joints, parent_group)
                for joint in joints:
                    logging.debug("{}Resetting joint '{}'...".format(
                        SPACE, joint))
                    for channel in ('r', 'jo'):
                        for axis in 'xyz':
                            attr = '{}.{}{}'.format(joint, channel, axis)
                            logging.debug("{}- {}".format(SPACE * 2, attr))
                            mc.setAttr(attr, 0)

        # ---------------------------------------------------------------------

        # Get joints list -----------------------------------------------------
        joints = []
        for side_joints in sided_joints.values():
            joints.extend(side_joints)

        logging.debug('joints:')
        for joint in joints:
            logging.debug('{}- {}'.format(SPACE, joint))
        # ---------------------------------------------------------------------

        if auto_skin:
            # Skin joints to the lattice --------------------------------------
            mc.skinCluster(joints, lattice_transform, tsb=True)
            # -----------------------------------------------------------------
        joints.insert(0, root_joint)
    finally:
        mc.undoInfo(closeChunk=True)

    return joints


def rig_ffd(
        lattice_transform,
        axis=lib.DEFAULT_DIRECTION,
        shape_aspect=lib.DEFAULT_FFD_CONTROLLER,
        shape_direction=lib.DEFAULT_DIRECTION,
        add_nulls=True,
        auto_skin=True,
        auto_rig=False,
        auto_color=True,
        rig_mode=lib.DEFAULT_FFD_RIG_MODE,
        base_name=''):
    """
    Rig Ffd.

    Create one joint and controller per lattice point and skin the Lattice with
    them.
    """
    mc.undoInfo(openChunk=True)
    try:
        joints = joints_from_ffd(
            lattice_transform,
            axis=axis,
            add_nulls=add_nulls,
            auto_skin=auto_skin,
            base_name=base_name)
        if not joints:
            raise RuntimeError('No joint created during joints_from_ffd!')
        logging.debug('joints:')
        for joint in joints:
            logging.debug('{}- {}'.format(SPACE, joint))

        if auto_rig:
            logging.debug(
                "{}Auto_rigging {} joints...".format(SPACE, len(joints)))
            controllers, followers_dict = rig_tools.rig_items(
                joints,
                shape_preset=shape_aspect,
                add_nulls=add_nulls,
                base_name='',
                direction=shape_direction,
                scale=(1, 1, 1),
                rig_mode=rig_mode)
            logging.debug('controllers:')
            for controller in controllers:
                logging.debug('{}- {}'.format(SPACE, controller))
            if controllers:
                if auto_color:
                    logging.info('Applying auto_color ...')
                    display.set_auto_color(controllers)
            return controllers
        else:
            return joints
    finally:
        mc.undoInfo(closeChunk=True)
