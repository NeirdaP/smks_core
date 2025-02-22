"""Rivet Module."""
from typing import List, Tuple

from maya import cmds

from smks_core.src.logging import LOGGER, SPACE, get_
from smks_core.src.maya.naming_conventions.constants import \
    DEFAULT_NAMING_CONVENTION
from smks_core.src.maya.naming_conventions.naming_convention import \
    NamingConvention

from smks_core.src.maya.nodes.attributes.add import add_attr
from smks_core.src.maya.decorators import undoable
from smks_core.src.maya.nodes.attributes.enums import MayaAttributeType
from smks_core.src.maya.nodes.attributes.get.cmds import filter_fake_list_value
from smks_core.src.maya.nodes.create.dag import dag_node
from smks_core.src.maya.nodes.shapes.enums import MayaShapeType
from smks_core.src.maya.nodes.shapes.presets.enums import ShapePreset
from smks_core.src.maya.nodes.types.enums import MayaDgType
from smks_core.src.maya.nodes.xforms.cmds import get_world_matrix
from smks_core.src.maya.nodes.xforms.enums import MayaXform

from smks_core.src.maya.rigging.constants import (DEFAULT_AIM_AXIS,
                                                  DEFAULT_TRANSFORM_TYPE)
from smks_core.src.maya.nodes.shapes.get.pymel import get_geometry_nearest_uv
from smks_core.src.maya.nodes.xforms.pymel import get_distance_between_items
from smks_core.src.python.maths.constants import AXES
from smks_core.src.python.maths.data_formats import Vector3D
from smks_core.src.python.maths.tools import get_dot_product


@undoable
def create_rivet(
        edges,
        transform_type: MayaXform=DEFAULT_TRANSFORM_TYPE,
        shape_type: MayaShapeType=MayaShapeType.LOCATOR,
        shape_preset: ShapePreset=ShapePreset.LOCATORTHICK,
        shape_direction: Vector3D=DEFAULT_AIM_AXIS,
        item_ref_position: str=None,
        check_twist: bool=True,
        name: str='new',
        delete_tmp_curves: bool=True,
        rivet_suffix: str='rivet',
        naming_convention: NamingConvention=DEFAULT_NAMING_CONVENTION):
    """Create rivet."""
    if len(edges) != 2:
        raise RuntimeError('Please provide 2 edges.')

    base_name = f'{name}_{rivet_suffix}'

    # Override transform and shape types if none is specified
    if not transform_type:
        transform_type = DEFAULT_TRANSFORM_TYPE
        LOGGER.warning('No transform type has been provided, hence default '
                       f'transform type  ({transform_type}) will be used.')
    if not shape_type:
        shape_type = 'locator'
        LOGGER.warning(f'No shape type has been provided, hence default shape '
                       f'type ({shape_type}) will be used.')

    loft = create_node(base_name, MayaDgType.LOFT, naming_convention)
    set_loft_attributes(loft)
    LOGGER.info(f'loft: {loft} (type: {type(loft)})')

    point_on_surface_info = create_node(base_name,
                                        MayaDgType.POINT_ON_SURFACE_INFO,
                                        naming_convention)
    l_cvs = []
    tmp_curves = []
    for i, edge in enumerate(edges):
        # Get transform name from edge name
        curve_from_mesh_edge = get_curve_from_mesh_edge(base_name, edge,
                                                        naming_convention)
        output_node = curve_from_mesh_edge
        if check_twist:
            tmp_curve = create_tmp_curve(base_name, naming_convention)
            cvs = get_cvs_from_curve_from_mesh_edge_node(curve_from_mesh_edge,
                                                         tmp_curve)
            if l_cvs:
                if is_twisted(cvs, l_cvs):
                    output_node = reverse_curve(base_name,
                                                curve_from_mesh_edge)
            else:
                l_cvs = list(cvs)
            tmp_curves.append(tmp_curve)

        if not output_node:
            raise RuntimeError(f'Expected output_node, got: {output_node}')
        LOGGER.info(f'cmds.connectAttr(\'{output_node}.oc\', '
                    f'\'{loft}.ic[{i}]\')')
        cmds.connectAttr(f'{output_node}.oc', f'{loft}.ic[{i}]')
    value = cmds.getAttr(f'{loft}.os')
    LOGGER.info(f'loft.os: {value}')

    if tmp_curves and delete_tmp_curves:
        cmds.select(clear=True)
        cmds.delete(tmp_curves)

    # rivet_item = create.create_items(
    #     transform_type=transform_type,
    #     shape_type=shape_type,
    #     shape_preset=shape_preset,
    #     shape_direction=shape_direction,
    #     name=base_name)

    LOGGER.debug(f'transform_type: {transform_type}')
    rivet_xform = dag_node(transform_type=transform_type,
                          shape_type=shape_type,
                          shape_preset=shape_preset,
                          shape_direction=shape_direction,
                          name=base_name)
    rivet_xform = str(rivet_xform)
    LOGGER.debug(f'rivet_xform: {rivet_xform}')

    # get settings
    if item_ref_position:
        settings_dict = get_position_settings(loft, item_ref_position)
        tan_attr, up_vector = get_orient_settings(point_on_surface_info,
                                               item_ref_position)
    else:
        default_value = .5
        settings_dict = {'parameterU': default_value,
                         'parameterV': default_value,
                         'turnOnPercentage': 1}
        tan_attr = 'tangentV'
        up_vector = (0, 0, 1)
    LOGGER.debug(f'{SPACE}settings_dict: {settings_dict}')

    aim_constraint = create_aim_constraint(rivet_xform, base_name, up_vector)

    # Set pointOnSurfaceInfo attributes
    cmds.connectAttr(f'{loft}.outputSurface',
                     f'{point_on_surface_info}.inputSurface')

    cmds.connectAttr(f'{point_on_surface_info}.position',
                     f'{rivet_xform}.translate')

    for key, value in settings_dict.items():
        new_attr = add_attr(rivet_xform, MayaAttributeType.DOUBLE, key,
                            min_value=0, max_value=1, dv=value)
        dest_attr = f'{point_on_surface_info}.{key}'
        LOGGER.info(f'new_attr: {new_attr}')
        LOGGER.info(f'dest_attr: {dest_attr}')
        LOGGER.info(f'cmds.connectAttr(\'{new_attr}\', \'{dest_attr}\')')
        cmds.connectAttr(str(new_attr), dest_attr)
        # cmds.setAttr('{}.{}'.format(pointOnSurfaceInfo, key), value)
    for source, destination in (('n', 'tg[0].tt'), (tan_attr, 'wu')):
        cmds.connectAttr(f'{point_on_surface_info}.{source}',
                       f'{aim_constraint}.{destination}')

    cmds.select(rivet_xform, replace=True)

    return rivet_xform


def create_node(
        base_name, node_type,
        naming_convention: NamingConvention=DEFAULT_NAMING_CONVENTION):
    node_name = naming_convention.get_name(core_name=base_name,
                                           item_type=node_type)
    return cmds.createNode(node_type.value, name=node_name)


def create_aim_constraint(
        rivet_item: str, base_name: str, up_vector: Vector3D,
        naming_convention: NamingConvention=DEFAULT_NAMING_CONVENTION):
    node_type = MayaXform.AIM_CONSTRAINT
    name = naming_convention.get_name(base_name, item_type=node_type)
    aim_constraint = cmds.createNode(node_type.value, p=rivet_item, name=name)
    cmds.setAttr(f'{aim_constraint}.tg[0].tw', 1)
    for attr, value in (('a', (0, 1, 0)), ('u', up_vector)):
        cmds.setAttr(f'{aim_constraint}.{attr}', *value, type='double3')

    for axis in AXES:
        for channel in 'trs':
            cmds.setAttr(f'{aim_constraint}.{channel}{axis}', k=False)
        cmds.connectAttr(f'{aim_constraint}.cr{axis}', f'{rivet_item}.r{axis}')
    return aim_constraint


def set_loft_attributes(loft):
    # set loft attributes
    cmds.setAttr(f'{loft}.ic', s=2)
    for attr in ('u', 'rsn'):
        cmds.setAttr(f'{loft}.{attr}', True)


def get_curve_from_mesh_edge(
        base_name: str, edge: str,
        naming_convention: NamingConvention=DEFAULT_NAMING_CONVENTION) -> str:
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
    node_name = naming_convention.get_name(core_name=base_name,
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
    node_name = naming_convention.get_name(core_name=base_name,
                                           item_type=node_type,
                                           extra_part=str(1))
    return cmds.curve(d=1, p=[(0, 0, 0), (0, 1, 0)], name=node_name)

def get_cvs_from_curve_from_mesh_edge_node(curve_from_mesh_edge,
                                           curve) -> List[str]:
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


def is_twisted(cvs, l_cvs) -> bool:
    """
    Returns:
        True if any side length appears longer than diagonals length.

    """
    twist = False
    for j in range(2):
        side_cvs = (cvs[j], cvs[1 - j])
        diag_cvs = (cvs[j], l_cvs[j])
        side_length = get_distance_between_items(*side_cvs)
        LOGGER.debug(f'{get_(7)}side {j} ({side_cvs}) length: '
                     f'{side_length}')

        diagonal_length = get_distance_between_items(*diag_cvs)
        LOGGER.debug(f'{get_(7)}diag {j} ({diag_cvs}) length: '
                     f'{diagonal_length}')

        if side_length > diagonal_length:
            LOGGER.debug(f'{get_(8)}side {j}: dist({cvs[j]} > '
                         f'{l_cvs[j]})')
            LOGGER.warning(f"{get_(8)}Side {j} ({side_length}) is "
                           f"longer than diagonal {j} "
                           f"({diagonal_length}) which may result "
                           f"in a twisted loft. Reversing curve's "
                           f"direction")
            twist = True
    return twist


def get_position_settings(loft, item_ref_position):
    u_value, v_value = get_geometry_nearest_uv(input_geometry=loft,
            item_ref_position=item_ref_position)

    LOGGER.debug(f'nearest uv position: {u_value}, {v_value}')
    return {'parameterU': u_value, 'parameterV': v_value,
            'turnOnPercentage': 0}


def get_orient_settings(point_on_surface_node: str,
                        item_ref_position: str) -> Tuple[str, Vector3D]:
    """
    Adjust the rivet orient so that it fits the item_ref_position's orient.
    Returns:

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
            tangent_vector = filter_fake_list_value(cmds.getAttr(tan_attr))
            LOGGER.info(f'tangent_vector: {tangent_vector}')
            dot_product = get_dot_product(vector, tangent_vector)
            LOGGER.info(f'\tdot product: {dot_product}')
            if dot_product > 0:  # vectors are aligned
                LOGGER.info(f'perfect match between axis {axis} and {attr}')
                return tan_attr, vector
