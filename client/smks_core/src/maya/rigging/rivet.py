"""Rivet Module."""
from dataclasses import dataclass

# Maya
from maya import cmds


# Core - Smks Utils
from smks_core.src.smks_utils.logging.utils import get_
from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.smks_utils.maths import AXES, Vector3, get_dot_product

# Core - Maya
from smks_core.src.maya.core.maths_utils import filter_fake_list_value

from smks_core.src.maya.naming_conventions.constants import (
    DEFAULT_NAMING_CONVENTION)
from smks_core.src.maya.naming_conventions.maya_naming_convention import (
    MayaNamingConvention)

from smks_core.src.maya.core.nodes.builder_utils import (
    create_node, get_geometry_nearest_uv)
from smks_core.src.maya.core.nodes.dag.shapes.enums import MayaShapeType
from smks_core.src.maya.core.nodes.dg import MayaDgType
from smks_core.src.maya.core.nodes.transform_utils import get_world_matrix
from smks_core.src.maya.core.nodes.dag.transforms.enums import MayaXform


def create_aim_constraint(
        rivet_item: str, base_name: str,
        aim_vector: Vector3, up_vector: Vector3,
        naming_convention: MayaNamingConvention=DEFAULT_NAMING_CONVENTION):
    node_type = MayaXform.AIM_CONSTRAINT
    name = naming_convention.compute_name(base_name, item_type=node_type)
    aim_constraint = cmds.createNode(node_type.value, p=rivet_item, name=name)
    cmds.setAttr(f'{aim_constraint}.tg[0].tw', 1)
    for attr, value in (('a', aim_vector), ('u', up_vector)):
        cmds.setAttr(f'{aim_constraint}.{attr}', *value, type='double3')

    for axis in AXES:
        for channel in 'trs':
            cmds.setAttr(f'{aim_constraint}.{channel}{axis}', k=False)
        cmds.connectAttr(f'{aim_constraint}.cr{axis}', f'{rivet_item}.r{axis}')
    return aim_constraint


def create_loft(
        base_name,
        naming_convention:MayaNamingConvention=DEFAULT_NAMING_CONVENTION) -> str:
    loft = create_node(MayaDgType.LOFT, core_name=base_name,
                       naming_convention=naming_convention)
    cmds.setAttr(f'{loft}.ic', s=2)
    cmds.setAttr(f'{loft}.degree', 1)
    cmds.setAttr(f'{loft}.u', True)
    cmds.setAttr(f'{loft}.rsn', True)
    return loft


def get_curve_from_mesh_edge(
        base_name: str, edge: str,
        naming_convention: MayaNamingConvention=DEFAULT_NAMING_CONVENTION) -> str:
    """Create curveFromMeshEdge node"""
    item_name = edge.split('.')[0]

    edge_digits = [int(s) for s in edge.split('[')[-1].split(']')
                   if s.isdigit()]
    if len(edge_digits) != 1:
        raise RuntimeError('More than one index has been detected from '
                           f'edge {edge}.')
    edge_index = edge_digits[0]
    LOGGER.debug(f'{get_(2)}edge_index: {edge_index}')

    node_type = MayaDgType.CURVE_FROM_MESH
    node_name = naming_convention.compute_name(core_name=base_name,
                                               item_type=node_type,
                                               extra_part=str(1))

    curve_from_mesh_edge = cmds.createNode(node_type.value, name=node_name)

    # Set curveFromMeshEdge attributes
    for attr, value in zip(('ihi', 'ei[0]'), (1, edge_index)):
        cmds.setAttr(f'{curve_from_mesh_edge}.{attr}', value)
    cmds.connectAttr(f'{item_name}.w', f'{curve_from_mesh_edge}.im')
    return curve_from_mesh_edge


def create_tmp_curve(base_name, naming_convention=DEFAULT_NAMING_CONVENTION):
    """
    Returns:
        A Temporary two points linear nurbsCurve transform.
    """
    node_type = MayaShapeType.NURBS_CURVE
    node_name = naming_convention.compute_name(core_name=base_name,
                                               item_type=node_type,
                                               extra_part=str(1))
    return cmds.curve(d=1, p=[(0, 0, 0), (0, 1, 0)], name=node_name)

def get_cvs_from_curve_from_mesh_edge_node(curve_from_mesh_edge,
                                           curve) -> list[str]:
    shapes = cmds.listRelatives(curve, shapes=True)
    assert len(shapes) == 1, f'Expected a single shape, got: {shapes}.'
    shape = shapes[0]
    LOGGER.debug(f'{get_(4)}- {shape}')
    cmds.connectAttr(f'{curve_from_mesh_edge}.oc', f'{shape}.cr')
    cvs = cmds.ls(f'{shape}.cv[*]', fl=True, sn=True)
    if not cvs:
        raise RuntimeError(f'No Cv could be found from curveShape: {shape}.')
    return cvs


def reverse_curve(base_name: str, curve: str) -> str:
    """
    Args:
        base_name: Base name for the reverseCurve node naming.
        curve: Maya Nurbs Curve

    Returns:
        Reversed curve
    """
    node_type = MayaDgType.REVERSE_CURVE.value
    reversed_curve = cmds.createNode(node_type,
                                     name=f'{base_name}_{node_type}')
    cmds.connectAttr(f'{curve}.oc', f'{reversed_curve}.ic')
    return reversed_curve


def get_position_settings(input_geometry: str,
                          ref_position_item: str) -> dict[str, float]:
    u_value, v_value = get_geometry_nearest_uv(input_geometry,
                                               ref_position_item)

    LOGGER.debug(f'nearest uv position: {u_value}, {v_value}')
    return {'parameterU': u_value, 'parameterV': v_value,
            'turnOnPercentage': 1}

@dataclass
class OrientSettings:
    attribute: str
    tangent_vector: Vector3


def get_orient_settings(point_on_surface_node: str,
                        item_ref_position: str) -> OrientSettings:
    """
    Adjust the rivet orient so that it fits the item_ref_position's orient.
    Returns:
        Tuple(attribute(str), Vector3D)
    """
    matrix = get_world_matrix(item_ref_position)
    x_vector = matrix[0:3]
    y_vector = matrix[4:7]
    z_vector = matrix[8:11]
    LOGGER.info(f'point_on_surface_node: {point_on_surface_node}')
    for vector, axis in zip((x_vector, y_vector, z_vector), AXES):
        for attr in ('tangentU', 'tangentV'):
            LOGGER.info('')
            LOGGER.info(f'vector: {vector}')
            tan_attr = f'{point_on_surface_node}.{attr}'
            LOGGER.info(f'full_attr: {tan_attr}')
            tangent_value = filter_fake_list_value(cmds.getAttr(tan_attr))
            tangent_vector = Vector3(*tangent_value)
            LOGGER.info(f'tangent_vector: {tangent_vector}')
            dot_product = get_dot_product(vector, tangent_vector)
            LOGGER.info(f'\tdot product: {dot_product}')
            if dot_product > 0:  # vectors are aligned
                LOGGER.info(f'perfect match between axis {axis} and {attr}')
                return OrientSettings(tan_attr, tangent_vector)
            elif dot_product < 0:  # vector are opposite
                LOGGER.info(f'opposite orientation between axis {axis} and'
                            f' {attr}')
                return OrientSettings(tan_attr, tangent_vector)
                # Maybe need to revert vector
