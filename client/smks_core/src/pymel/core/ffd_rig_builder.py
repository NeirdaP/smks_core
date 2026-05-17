from pymel import core as pm

# Core - Utils
from smks_core.src.smks_utils.logging import LOGGER, SPACE, Indent, get_

# Core - Maya
from smks_core.src.maya.core.defaults import (DEFAULT_FFD_CONTROLLER,
                                              DEFAULT_AIM_AXIS,
                                              DEFAULT_FFD_RIG_MODE)
from smks_core.src.maya.core.nodes.dag.hierarchy import add_null
from smks_core.src.maya.core.nodes.dag.shapes.enums import MayaShapeType
from smks_core.src.maya.core.nodes.dag.transforms.enums import MayaXform
from smks_core.src.maya.core.nodes.rigging_enums import RigDagType
from smks_core.src.maya.core.nodes.dag.transforms.local_rotation_axes import (
    show_local_axes)
from ...maya.core.decorators import undoable
from smks_core.src.maya.naming_conventions import DEFAULT_NAMING_CONVENTION

# Local Relative Imports
from .create_placed_item import create_placed_item
from .nodes.dag.shapes.utils import get_atomic_components
from .utils import rig_items, set_auto_color


@undoable
def create_sided_joints_from_ffd(lattice_transform, axis=DEFAULT_AIM_AXIS,
                                 base_name='',
                                 naming_convention=DEFAULT_NAMING_CONVENTION):
    """Create joints with side prefix from given lattice and axis."""
    lattice_points = get_sided_points_from_ffd(lattice_transform, axis=axis)

    # Create sided joints
    sided_joints = {}

    # Create Root joint ---------------------------------------------------
    center_points = lattice_points.get('c')
    LOGGER.info('center_points: {}'.format(center_points))
    if not center_points:
        raise RuntimeError('No Center points')

    lattice_transform_short = lattice_transform.split('|')[-1]

    core_name = lattice_transform_short
    if base_name:
        core_name = base_name

    orientation = pm.xform(lattice_transform, q=True, ws=True, ro=True)
    result = create_placed_item(center_points,
                                    transform_type=MayaXform.JOINT,
                                    shape_type=MayaShapeType.LOCATOR,
                                    # shape_preset=DEFAULT_TRANSFORM_TYPE,
                                    aim_target_position=(),
                                    up_target_position=(), local_axis=True,
                                    name='c_{}_root_jnt'.format(core_name),
                                    naming_convention=naming_convention,
                                    item_type=RigDagType.SKIN_JOINT)
    root_joint = result.transform
    pm.xform(root_joint, ws=True, ro=orientation)
    sided_joints['root'] = root_joint
    # ---------------------------------------------------------------------

    c_count = 0
    l_count = 0
    r_count = 0

    sided_joints['l'] = []
    sided_joints['c'] = []
    sided_joints['r'] = []
    for side_prefix, points in lattice_points.items():
        count = ''
        for point in points:
            LOGGER.debug('{}point: {}'.format(SPACE, point))
            if side_prefix == 'l':
                l_count += 1
                count = str(l_count)
            elif side_prefix == 'r':
                r_count += 1
                count = str(r_count)
            else:
                c_count += 1
                count = str(c_count)

            LOGGER.debug('{}side_prefix: {}'.format(
                SPACE * 2, side_prefix))
            LOGGER.debug('{}count: {}'.format(SPACE * 2, count))

            position = pm.xform(point, q=True, ws=True, t=True)
            orientation = pm.xform(lattice_transform, q=True, ws=True, ro=True)
            pm.select(cl=True)
            joint = pm.joint(
                p=position,
                name='_'.join((side_prefix, core_name, count, 'skin')))
            pm.xform(joint, ro=orientation, ws=True)
            show_local_axes(joint)
            sided_joints[side_prefix].append(joint)

    # pprint.pprint(sided_joints)

    return sided_joints


@undoable
def joints_from_ffd(
        lattice_transform,
        axis=DEFAULT_AIM_AXIS,
        add_nulls=True,
        auto_skin=True,
        base_name=''):
    """
    Joints from Ffd.

    Create one joint per lattice point and optionnally skin the Lattice with
    them.
    """
    # Create Sided Joints -------------------------------------------------
    sided_joints = create_sided_joints_from_ffd(
        lattice_transform, axis=axis, base_name=base_name)

    # Get root
    root_joint = sided_joints.get('root')
    root_matrix = pm.xform(root_joint, q=True, ws=True, matrix=True)
    if add_nulls:
        root_null = add_null(root_joint)
        LOGGER.debug('root_null: {}'.format(root_null))
    del sided_joints['root']

    # Create Null and parent Groups for the Joints ------------------------
    for side_prefix, joints in sided_joints.items():
        nulls = []
        if add_nulls:
            nulls = [add_null(joint) for joint in joints]
        # if add_nulls:
        #     for joint in joints:
        #         null = add_null(joint)
        #         nulls.append(null)

        lattice_transform_short = lattice_transform.split('|')[-1]
        parent_name = '_'.join(
            (side_prefix, lattice_transform_short, 'skin', 'grp'))
        if not pm.objExists(parent_name):
            parent_group = pm.createNode('transform', name=parent_name)
            pm.xform(parent_group, ws=True, matrix=root_matrix)
            pm.parent(parent_group, root_joint)
        else:
            parent_group = parent_name

        if nulls:
            pm.parent(nulls, parent_group)
        else:
            pm.parent(joints, parent_group)
            for joint in joints:
                LOGGER.debug("{}Resetting joint '{}'...".format(
                    SPACE, joint))
                for channel in ('r', 'jo'):
                    for axis in 'xyz':
                        attr = '{}.{}{}'.format(joint, channel, axis)
                        LOGGER.debug("{}- {}".format(SPACE * 2, attr))
                        pm.setAttr(attr, 0)

    # ---------------------------------------------------------------------

    # Get joints list -----------------------------------------------------
    joints = []
    for side_joints in list(sided_joints.values()):
        joints.extend(side_joints)

    LOGGER.debug('joints:')
    for joint in joints:
        LOGGER.debug('{}- {}'.format(SPACE, joint))
    # ---------------------------------------------------------------------

    if auto_skin:
        # Skin joints to the lattice --------------------------------------
        pm.skinCluster(joints, lattice_transform, tsb=True)
        # -----------------------------------------------------------------
        joints.insert(0, root_joint)

    return joints


@undoable
def rig_ffd(lattice_transform, axis=DEFAULT_AIM_AXIS,
            shape_aspect=DEFAULT_FFD_CONTROLLER,
            shape_direction=DEFAULT_AIM_AXIS, add_nulls=True,
            auto_skin=True, auto_rig=False, auto_color=True,
            rig_mode=DEFAULT_FFD_RIG_MODE, base_name='', indent=0):
    """
    Rig Ffd.

    Create one joint and controller per lattice point and skin the Lattice with
    them.
    """
    ind = Indent(indent)

    # -------------------------------------------------------------------------
    LOGGER.debug('{}Joints from FFD...'.format(ind.nt()))
    joints = joints_from_ffd(
        lattice_transform,
        axis=axis,
        add_nulls=add_nulls,
        auto_skin=auto_skin,
        base_name=base_name)
    if not joints:
        raise RuntimeError('No joint created during joints_from_ffd!')

    LOGGER.debug('joints:')
    for joint in joints:
        LOGGER.debug('{}- {}'.format(SPACE, joint))
    # -------------------------------------------------------------------------

    if auto_rig:
        # ---------------------------------------------------------------------
        LOGGER.debug(f'{get_(0)}Auto_rigging {len(joints)} joints...')

        scale = 1

        LOGGER.debug(f'{get_(1)}{joints=}')
        LOGGER.debug(f'{get_(1)}{shape_aspect=}')
        LOGGER.debug(f'{get_(1)}{add_nulls=}')
        LOGGER.debug(f'{get_(1)}{base_name=}')
        LOGGER.debug(f'{get_(1)}{shape_direction=}')
        LOGGER.debug(f'{get_(1)}{scale=}')
        LOGGER.debug(f'{get_(1)}{rig_mode=}')

        controllers = rig_items(joints, shape_preset=shape_aspect,
                                add_nulls=add_nulls,
                                direction=shape_direction,
                                scale=scale,
                                rig_mode=rig_mode)

        LOGGER.debug('controllers:')
        for controller in controllers:
            LOGGER.debug(f'{get_(1)}- {controller}')

        if controllers and auto_color:
            LOGGER.debug(f'Applying auto_color on {len(controllers)} '
                         f'controllers...')
            set_auto_color(controllers)
        return controllers
    else:
        return joints


@undoable
def get_sided_points_from_ffd(lattice_transform, axis=(1, 0, 0)):
    """Return a dict with 3 side keys 'l', 'r' and 'c' including points."""

    LOGGER.debug("lattice_transform: {}".format(lattice_transform))
    LOGGER.debug("axis: {}".format(axis))

    lattice_shapes = pm.listRelatives(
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

    LOGGER.info("lattice_shapes ({}):".format(len(lattice_shapes)))
    points = {}
    for side in 'lrc':
        points[side] = []
    for shape in lattice_shapes:
        LOGGER.info('{}- {}'.format(SPACE, shape))
        # Get lattice points
        lattice_points = get_atomic_components([shape])
        if lattice_points:
            LOGGER.info(
                "{}lattice_points ({}): {}".format(
                    SPACE * 2, len(lattice_points), lattice_points))
            for lattice_point in lattice_points:
                LOGGER.info('{}{}'.format(SPACE * 3, lattice_point))
        ffd_relatives = set(
            pm.listConnections(lattice_shapes, type='ffd'))
        ffd_relatives = list(ffd_relatives)
        LOGGER.info('ffd_relatives: {}'.format(ffd_relatives))

        divisions = []
        for channel in 'stu':
            divisions.append(
                pm.getAttr('{}.{}Divisions'.format(shape, channel)))
        LOGGER.info("divisions: {}:".format(divisions))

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
                LOGGER.info('divisions_amount: {}'.format(
                    divisions_amount))

                half = divisions_amount // 2
                LOGGER.info('half: {}'.format(half))

                rest = divisions_amount % 2
                LOGGER.info('rest: {}'.format(rest))

                half_amount = divisions_amount // 2
                LOGGER.info('half_amount: {}'.format(half_amount))

                first_half_pattern = f'[0:{half - 1}]'
                LOGGER.info(f'first_half_pattern: {first_half_pattern}')
                last_half_pattern = f'[{half + 1}:{divisions_amount}]'
                LOGGER.info(f'last_half_pattern: {last_half_pattern}')

                axis_index = i

                if ax < 0:
                    left_half_pattern = first_half_pattern
                    right_half_pattern = last_half_pattern
                elif ax > 0:
                    left_half_pattern = last_half_pattern
                    right_half_pattern = first_half_pattern
        LOGGER.info('axis_index: {}'.format(axis_index))

        settings = ((left_half_pattern, 'l'), (right_half_pattern, 'r'))
        # Get Axis Pattern
        left_points = []
        right_points = []
        for side_pattern, side_prefix in settings:
            LOGGER.info(f'{SPACE}side: {side_prefix}')
            axis_pattern = ''
            for i, value in enumerate('***'):
                if i == axis_index:
                    axis_pattern += side_pattern
                else:
                    axis_pattern += f'[{value}]'
            LOGGER.info(f'{SPACE * 2}axis_pattern: {axis_pattern}')

            half_pattern = f'{shape}.pt{axis_pattern}'
            LOGGER.info(f'{SPACE * 2}half_pattern: {half_pattern}')

            LOGGER.info(
                '{}pm.ls({}, r=True)'.format(
                    SPACE * 2, half_pattern))
            side_points = pm.ls(half_pattern, flatten=True)
            if not side_points:
                raise RuntimeError(
                    'Unable to find side_points from pattern.')
            LOGGER.info('{}side_points:'.format(SPACE * 2))
            for point in side_points:
                LOGGER.info('{}{}'.format(SPACE * 3, point))
            if side_prefix == 'l':
                left_points = list(side_points)
            elif side_prefix == 'r':
                right_points = list(side_points)

        LOGGER.info('left_points:')
        for point in left_points:
            LOGGER.info('{}{}'.format(SPACE, point))

        LOGGER.info('right_points:')
        for point in right_points:
            LOGGER.debug('{}{}'.format(SPACE, point))

        for point in lattice_points:
            if point in left_points:
                points['l'].append(point)
            elif point in right_points:
                points['r'].append(point)
            else:
                points['c'].append(point)
    return points
