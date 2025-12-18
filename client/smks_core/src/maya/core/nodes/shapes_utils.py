# Maya
from maya import cmds

# Core - Utils
from smks_core.src.smks_utils.logging import LOGGER, SPACE
from smks_core.src.smks_utils.maths import Vector3

# Core - Maya
from smks_core.src.maya.decorators import undoable

from smks_core.src.maya.naming_conventions import (DefaultNames,
                                                   DEFAULT_NAMING_CONVENTION)
from smks_core.src.maya.rigging.constants import (DEFAULT_AIM_AXIS,
                                                  DEFAULT_CONTROLLER,
                                                  DEFAULT_TRANSFORM_TYPE)

# Local Relative Imports
from .attributes.connections import break_connections
from .dag.enums import RigDagType
from .dag.utils import dag_node
from .dg import MayaDgType
from .xforms import MAYA_IDENTITY, RotateOrder
from .xforms.cmds import get_world_matrix, update_matrix_position
from .xforms.constants import DEFAULT_SCALE, DEFAULT_ALWAYS_DRAW_ON_TOP_STATE
from .xforms.enums import MayaXform


def create_controller(core_name=DefaultNames.CONTROLLER,
        rig_dag_type: RigDagType=RigDagType.CONTROLLER,
        matrix=MAYA_IDENTITY,
        naming_convention=DEFAULT_NAMING_CONVENTION,
        parent=None,
        side=None,
        extra_part: str=None,
        scale: Vector3=DEFAULT_SCALE,
        shape_direction=DEFAULT_AIM_AXIS,
        shape_preset=DEFAULT_CONTROLLER,
        line_width: float=-1,
        rotate_order: RotateOrder=RotateOrder.XYZ,
        transform_type: MayaXform=DEFAULT_TRANSFORM_TYPE,
        always_on_top: bool=DEFAULT_ALWAYS_DRAW_ON_TOP_STATE,
        dry: bool=False) -> str | list[str]:
    """
    Return a new controller item
    """
    name = naming_convention.get_name(core_name=core_name,
                                      item_type=rig_dag_type, side=side,
                                      extra_part=extra_part)
    dag_node_result = dag_node(name=name,
                               rig_dag_type=rig_dag_type,
                               parent=parent,
                               matrix=matrix,
                               scale=scale,
                               shape_direction=shape_direction,
                               shape_preset=shape_preset,
                               transform_type=transform_type,
                               line_width=line_width,
                               rotate_order=rotate_order,
                               always_on_top=always_on_top,
                               dry=dry)
    if dry:
        assert isinstance(dag_node_result, list)
        for node in dag_node_result:
            assert isinstance(node, str)
        return dag_node_result
    else:
        assert  isinstance(dag_node_result, str)
        return dag_node_result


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
            cmds.connectAttr(f"{mo_path}.uValue", f"{md}.input1")
            cmds.setAttr(f"{md}.input2", i * 1.0 / n)
            cmds.connectAttr(f"{md}.output",
                             f"{loft_mo_path}.uValue")

        cmds.skinCluster(loft_curve, loft_joints, maximumInfluences=1,
                         name=skin_cluster_name)

    return True
