from typing import List, Union

from maya import cmds

from smks_core.src.exceptions import NoShapeError
from smks_core.src.headless.linguistics.english.tools import print_list
from smks_core.src.logging.singletons import LOGGER
from smks_core.src.maya.exceptions import MayaNodeTypeError
from smks_core.src.maya.naming_conventions.constants import (
    DEFAULT_NAMING_CONVENTION)
from smks_core.src.maya.naming_conventions.maya_naming_convention import (
    MayaNamingConvention)
from smks_core.src.maya.nodes.attributes.get.cmds import filter_fake_list_value
from smks_core.src.maya.nodes.builder import create_node
from smks_core.src.maya.nodes.dag.checks import check_maya_transform
from smks_core.src.maya.nodes.dag.shapes.enums import MayaShapeType
from smks_core.src.maya.nodes.node_types import get_maya_type
from smks_core.src.maya.nodes.dg.enums import MayaDgType
from smks_core.src.maya.nodes.xforms.enums import MayaXform
from smks_core.src.python.object_types import check_type


def get_shapes(transform: str):
    check_maya_transform(transform)
    return cmds.listRelatives(transform, shapes=True, fullPath=True) or []


def get_shape_color(shape) -> int:
    return cmds.getAttr(f'{shape}.overrideColor')


def get_deformables_from_items(items: List[str]) -> List[str]:
    print_list(items, 'items')
    items_flat = cmds.ls(items, fl=False)
    deformables = set()
    for item in items_flat:
        print(f'item: {item}')
        parts = item.split('.')
        if len(parts) >= 1:
            deformables.add(parts[0])
        else:
            raise NameError(f'Expected one or two parts from {item}, got: '
                            f'{parts}.')
    return list(deformables)


def has_nurbs_shape(transform: str) -> bool:
    """
    Args:
        transform: transform to check the shapes of.

    Returns:
        True if given transform has a NURBs typed shape, False otherwise.
    """
    shapes = cmds.listRelatives(transform, s=True) or []
    return any([cmds.objectType(shape) == MayaShapeType.NURBS_CURVE.value
                for shape in shapes])


def get_shape_from_transform(node: str, no_intermediate: bool=True) -> str:
    """
    If given node is a transform, return its shape
    Args:
        node: transform name
        no_intermediate: Set to True (default), to ignore intermediate shapes.

    Returns:
        shape name

    Raises:
        ValueError: if node is a transform and has more than one shape.
    """
    geometry_type = cmds.nodeType(node)
    if geometry_type in ('transform', 'joint'):
        shapes = cmds.listRelatives(node, c=True, s=True,
                                    noIntermediate=no_intermediate)
        if not len(shapes) == 1:
            raise ValueError(f'Expected exactly 1 shape for transform: '
                             f'{node}, got: {shapes}.')
        return shapes[0]
    else:
        return node


def get_geometry_nearest_uv(
        input_geometry: str, item_ref_position: str,
        naming_convention: MayaNamingConvention=DEFAULT_NAMING_CONVENTION):
    """Get geometry nearest UV."""
    input_type = get_maya_type(input_geometry)
    LOGGER.info(f'input_type: {input_type}')
    if input_type in MayaXform:
        shapes = cmds.listRelatives(input_geometry, shapes=True)
        amount = len(shapes)
        if amount > 1:
            raise ValueError(f'Expected a single shape, got {amount}: '
                             f'{shapes}.')
        input_geometry = shapes[0]
        input_type = get_maya_type(input_geometry)

    if input_type is MayaDgType.LOFT:
        node_type = MayaDgType.CLOSEST_POINT_ON_SURFACE
        output_attr_name = f'{input_geometry}.outputSurface'
        input_attr_name = 'inputSurface'
    elif input_type is MayaShapeType.MESH:
        node_type = MayaDgType.CLOSEST_POINT_ON_MESH
        output_attr_name = f'{input_geometry}.worldMesh[0]'
        input_attr_name = 'inMesh'
    elif input_type is MayaShapeType.NURBS_SURFACE:
        node_type = MayaDgType.CLOSEST_POINT_ON_SURFACE
        output_attr_name = f'{input_geometry}.worldSpace[0]'
        input_attr_name = 'inputSurface'
    else:
        raise TypeError(f'Unrecognized input_type: {input_type}')

    closest_point_node = create_node(node_type, core_name=input_geometry,
                                     naming_convention=naming_convention)

    # Connect input_position into closestPointOnSurface node inPosition attr
    input_world_position = cmds.xform(item_ref_position, query=True, ws=True,
                                      t=True)
    cmds.setAttr(f'{closest_point_node}.inPosition', *input_world_position)

    # Connect input_surface into closestPointOnSurface node inputSurface attr
    input_geo_attr = f'{closest_point_node}.{input_attr_name}'
    cmds.connectAttr(output_attr_name, input_geo_attr, force=True)

    # Get The UV Values
    u_value = cmds.getAttr(f'{closest_point_node}.parameterU')
    v_value = cmds.getAttr(f'{closest_point_node}.parameterV')

    if input_type is MayaDgType.LOFT:
        # normalize UVs because loft tends to output (1, 2) UVs range instead
        # of (0, 1).
        u_value, v_value = _normalize_uvs(input_geometry, output_attr_name,
                                          u_value, v_value,
                                          naming_convention=naming_convention)

    # Delete the closestPointOnSurface node
    cmds.select(clear=True)
    assert cmds.objExists(input_geometry), (f'Expected input_geometry, got: '
                                          f'{input_geometry}')

    # disconnect first, to avoid the loft node being deleted through connexion.
    cmds.disconnectAttr(output_attr_name, input_geo_attr)
    cmds.delete(closest_point_node)
    assert cmds.objExists(input_geometry), (f'Expected input_geometry, got: '
                                          f'{input_geometry}')
    return u_value, v_value


def _normalize_uvs(
        input_geometry: str, output_attr_name: str,
        u_value: float, v_value: float,
        naming_convention: MayaNamingConvention=DEFAULT_NAMING_CONVENTION):
    """generate a nurbs_surface to query the min max U V values."""
    nurbs_geometry = create_node(MayaShapeType.NURBS_SURFACE,
                                 core_name=input_geometry,
                                 naming_convention=naming_convention)
    nurbs_xform = cmds.listRelatives(nurbs_geometry, p=True)
    nurbs_create_attr = f'{nurbs_geometry}.create'
    cmds.connectAttr(output_attr_name, nurbs_create_attr)

    min_u, max_u = filter_fake_list_value(
            cmds.getAttr(f'{nurbs_geometry}.minMaxRangeU'))
    min_v, max_v = filter_fake_list_value(
            cmds.getAttr(f'{nurbs_geometry}.minMaxRangeV'))

    cmds.disconnectAttr(output_attr_name, nurbs_create_attr)
    cmds.delete(nurbs_geometry, nurbs_xform)

    return u_value - min_u, v_value - min_v


def get_shapes_from_node_type(node: str) -> List[str]:
    """
    Args:
        node: maya node to get shapes from.

    Returns:
        List of shape names

    Raises:
        MayaNodeTypeError: if node is neither a transform nor a shape.
        NoShapeError: if not shape target could be identified from node.
    """
    check_type(node, str, 'item')

    if not cmds.objExists(node):
        raise ValueError(f'Expected an existing item, got: {node}')

    node_type = get_maya_type(node)

    if node_type in (MayaXform.TRANSFORM, MayaXform.JOINT):
        shapes = get_shapes(node)
    elif node_type in MayaShapeType:
        shapes = [node]
    else:
        raise MayaNodeTypeError('Expected either a geometry transform or a '
                                f'shape, got: {node_type}.')

    if not shapes:
        raise NoShapeError(f'Expected shapes from node {node}, got: {shapes}')
    return shapes


def get_line_width(item):
    output_value: Union[float, List[float]] = cmds.getAttr(f'{item}.lineWidth')
    if isinstance(output_value, (tuple, list)):
        if len(set(output_value)) > 1:
            raise ValueError('Different line_width values have been found from: '
                             f'{item}')
        return output_value[0]
    else:
        return output_value