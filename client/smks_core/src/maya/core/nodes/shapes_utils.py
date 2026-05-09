# Maya
from __future__ import annotations

from maya import cmds

# Core - Utils
from smks_core.src.smks_utils.logging import LOGGER, SPACE
from smks_core.src.smks_utils.maths import AXES


# Core - Maya
from smks_core.src.maya.core.decorators import undoable

# Local Relative Imports
from .attributes.add import add_attr
from .attributes.connection_utils import connect_attributes
from .attributes.enums import MayaAttributeType
from .attributes.utils import set_attribute
from .constants import SCALE_FACTOR_DEFAULT_ATTR
from .dag.utils import break_connections
from .dg.utils import dg_node
from .builder_utils import create_controller
from .dg import MayaDgType
from .xforms import MAYA_IDENTITY
from .xforms.utils import update_matrix_position, get_world_matrix


MAYA_IDENTITY = tuple(MAYA_IDENTITY)

def get_evenly_spaced_matrices_along_curve(
        amount: int,
        curve: str,
        ref_orient_matrix=MAYA_IDENTITY) -> list:
    """
    Create the queried amount of joints, evenly spaced along the given
    curve.
    Args:
        amount: amount of joint
        curve: reference curve
        ref_orient_matrix: matrix to use as an orientation reference.
        (its position coordinate components will be ignored).

    Returns:
        List of matrices
    """
    curve_length = cmds.arclen(curve)
    LOGGER.info(f'curve_length: {curve_length}')
    if curve_length == 0:
        raise ValueError(f'Expected a curve length, got: {curve_length}')

    # Calculate the parameter interval between the points
    param_interval = curve_length / (amount - 1)

    # Iterate through the points and get their coordinates
    matrices = []
    for i in range(amount):
        # Calculate the parameter value for the current point
        parameter = i * param_interval / curve_length

        # Get the position of the point on the curve at the given parameter
        point = cmds.pointOnCurve(curve, parameter=parameter, position=True)
        matrix = update_matrix_position(ref_orient_matrix, point)
        matrices.append(matrix)
    return matrices


def create_evenly_spaced_circles_along_curve(curve: str, amount: int,
                                             ref_transform: str):
    ref_orient_matrix = get_world_matrix(ref_transform)
    micro_matrices = get_evenly_spaced_matrices_along_curve(
            amount, curve, ref_orient_matrix=ref_orient_matrix)
    for i, mtx in enumerate(micro_matrices):
        curve = create_controller(f'circle_{i + 1}', matrix=mtx)


@undoable
def create_motion_path_loft(locators, n=30):
    """
    Creates n linear curves of length loc1 - loc2 with decreasing uValue
    """
    LOGGER.info('Creating motion_path_loft...')

    cmds.motionPath()

    # get motion path nodes
    LOGGER.info(f'{SPACE}Getting motion path nodes from locators...')
    mo_path_nodes = []
    input_curves = []
    points = []
    for locator in locators:
        LOGGER.info(f'{SPACE * 2}- {locator}')
        connections = cmds.listConnections(locator, s=True, d=False)
        mo_paths = set(cmds.ls(connections, type=MayaDgType.MOTION_PATH.value))
        LOGGER.debug(f'{SPACE * 3}mo_paths: {mo_paths}')
        nodes_amount = len(mo_paths)
        if nodes_amount != 1:
            raise IndexError(f'Expected exactly 1 motionPath node, found: '
                             f'{nodes_amount}.')
        mo_path = list(mo_paths)[0]
        LOGGER.info(f'{SPACE * 3}mo_path: {mo_path}')

        connections = cmds.listConnections(f"{mo_path}.geometryPath",
                                           s=True, d=False, p=False)
        raw_input_curves = set(cmds.ls(connections))
        LOGGER.debug(f'{SPACE * 3}raw_input_curves: {raw_input_curves}')
        curves_amount = len(raw_input_curves)
        if curves_amount != 1:
            raise IndexError(f'Expected 1 nurbsCurve shape, found: '
                             f'{curves_amount}.')
        input_curve = list(raw_input_curves)[0]
        LOGGER.info(f'{SPACE * 3}input_curve: {input_curve}')

        mo_path_nodes.append(mo_path)
        input_curves.append(input_curve)

        position = cmds.xform(locator, q=True, ws=True, t=True)
        LOGGER.info(f'{SPACE * 3}position: {position}')
        points.append(position)

    locators_amount = len(locators)
    nodes_amount = len(mo_path_nodes)
    LOGGER.info(f'{SPACE}Found {locators_amount} motion path nodes from '
                f'{nodes_amount} locators')

    for i in range(n):
        LOGGER.info(f'{SPACE}- i = {i}')

        # Define names
        base_name = 'loft_{}'.format(i)
        curve_name = '_'.join([base_name, 'crv'])
        skin_cluster_name = '_'.join([base_name, 'crv'])

        LOGGER.info(f'{SPACE * 2}Creating loft_curve{curve_name}...')
        loft_curve = cmds.curve(d=1, p=points, name=curve_name)
        LOGGER.info(f'{SPACE * 3}loft_curve: {loft_curve}')

        loft_joints = []
        for point, mo_path, input_crv in zip(
                points, mo_path_nodes, input_curves):
            # Define names
            base_name = f"{mo_path}_{i}_loft"
            joint_name = f"{base_name}_jnt"
            mo_path_name = f"{base_name}_motionPath"
            md_name = f"{base_name}_md"

            LOGGER.info(f'{SPACE * 2}Creating joint node {joint_name}...')
            cmds.select(clear=True)
            loft_joint = cmds.joint(p=point, n=joint_name)
            LOGGER.info(f'{SPACE * 3}loft_joint: {loft_joint}')
            loft_joints.append(loft_joint)

            LOGGER.info(f'{SPACE * 2}Gathering parameters from '
                        f'mo_path_node...')
            params = {}
            for param in ('curve', 'worldUpType', 'worldUpObject'):
                LOGGER.info(f'{SPACE * 3}- {param}')
                params[param] = cmds.pathAnimation(
                        mo_path, **{'query': True, param: True})
                LOGGER.info(f'{SPACE * 4}{params[param]}')
            LOGGER.info(f'params: {params}')

            LOGGER.info(f'{SPACE * 2}Creating motionPath node {mo_path_name}'
                        f'...')

            command = (f"cmds.pathAnimation('{loft_joint}', "
                       f"name='{mo_path_name}', **{params})")
            LOGGER.info(f"{SPACE * 3}command: {command}")

            loft_mo_path = cmds.pathAnimation(loft_joint, name=mo_path_name,
                                              **params)
            LOGGER.info(f'{SPACE * 3}loft_mo_path: {loft_mo_path}')

            break_connections(f"{loft_mo_path}.uValue")

            # Create multDoubleLinear node
            LOGGER.info(f'{SPACE * 2}Creating multDoubleLinear node '
                        f'{mo_path_name}...')
            md = cmds.createNode(MayaDgType.MULT_DOUBLE_LINEAR.value,
                                 name=md_name)
            LOGGER.info(f'{SPACE * 3}md: {md}')
            connect_attributes(f"{mo_path}.uValue", f"{md}.input1")
            set_attribute(md, "input2", i * 1.0 / n)
            connect_attributes(f"{md}.output", f"{loft_mo_path}.uValue")

        cmds.skinCluster(loft_curve, loft_joints, maximumInfluences=1,
                         name=skin_cluster_name)
    return True


def add_shape_scale_factor_attribute(shape: str) -> str:
    """
    Add a scale_factor attribute on given shape that will multiply the
    coordinates of every shape points
    Args:
        shape: nurbsCurve shape to be multiplied

    Returns:
        new shape scale_factor attribute
    """
    attr = SCALE_FACTOR_DEFAULT_ATTR
    children_attrs = [f'{attr}{axis.upper()}' for axis in AXES]
    scale_factor_attr = add_attr(shape, MayaAttributeType.DOUBLE3, attr,
                                 children=children_attrs, dv=1)

    control_points_attr = f"{shape}.controlPoints"
    num_cvs = cmds.getAttr(control_points_attr, size=True)
    for i in range(num_cvs):
        point_coordinates = cmds.getAttr(f"{shape}.controlPoints[{i}]")[0]
        # Naming (use Naming Convention?)
        name = f'{shape}_pt{i}_scale_md'

        md = dg_node(MayaDgType.MULTIPLY_DIVIDE, name)
        set_attribute(md, "input1", point_coordinates)
        connect_attributes(scale_factor_attr, f"{md}.input2")
        connect_attributes(f"{md}.output",f"{control_points_attr}[{i}]")
    return scale_factor_attr
