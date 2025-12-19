from typing import List, Dict

from maya import cmds

# Core - Utils
from smks_core.src.smks_utils.logging import LOGGER, get_
from smks_core.src.smks_utils.maths import Vector3
from smks_core.src.smks_utils.python import check_type, check_types

# Core - Maya
from smks_core.src.maya.decorators import undoable
from smks_core.src.maya.naming_conventions import (MayaNamingConvention,
                                                   DEFAULT_NAMING_CONVENTION)
from smks_core.src.maya.core.nodes.attributes.connection_utils import connect_attributes
from smks_core.src.maya.core.nodes.attributes.enums import MayaAttributeType
from smks_core.src.maya.core.nodes.builder_utils import (create_node,
                                                         create_plane)
from smks_core.src.maya.core.nodes.dag.shapes.enums import MayaShapeType
from smks_core.src.maya.core.nodes.dag.shapes.nurbs_curves.presets import (
    ShapePreset)
from smks_core.src.maya.core.nodes.dg import MayaDgType
from ...maya.core.nodes.dag.transforms.enums import MayaXform
from smks_core.src.maya.rigging.constants import (DEFAULT_TRANSFORM_TYPE,
                                                  DEFAULT_AIM_AXIS)
from smks_core.src.maya.rigging.enums import RigModeName
from smks_core.src.maya.rigging.rivet import (create_loft,
                                              get_curve_from_mesh_edge,
                                              create_tmp_curve,
                                              get_cvs_from_curve_from_mesh_edge_node,
                                              reverse_curve,
                                              get_position_settings,
                                              get_orient_settings,
                                              create_aim_constraint)


# Local Relative Imports
from .nodes.attributes.utils import add_attr
from .nodes.dag.xforms.utils import get_distance_between_items
from .nodes.dag.dag_node_utils import dag_node


@undoable
def create_rivet(
        edges,
        transform_type: MayaXform=DEFAULT_TRANSFORM_TYPE,
        shape_type: MayaShapeType=MayaShapeType.LOCATOR,
        shape_preset: ShapePreset=ShapePreset.LOCATOR_THICK,
        shape_direction: Vector3=DEFAULT_AIM_AXIS,
        ref_position_item: str=None,
        check_twist: bool=True,
        name: str='new',
        delete_tmp_curves: bool=True,
        rivet_suffix: str='rivet',
        naming_convention: MayaNamingConvention=DEFAULT_NAMING_CONVENTION):
    """Create rivet."""
    if len(edges) != 2:
        raise RuntimeError('Please provide 2 edges.')

    if shape_type:
        check_type(shape_type, MayaShapeType, 'shape_type')

    base_name = f'{name}_{rivet_suffix}'

    # Override transform and shape rigging if none is specified
    if not transform_type:
        transform_type = DEFAULT_TRANSFORM_TYPE
        LOGGER.warning('No transform type has been provided, hence default '
                       f'transform type  ({transform_type}) will be used.')

    loft = create_loft(base_name, naming_convention=naming_convention)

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
                if _is_twisted(cvs, l_cvs):
                    output_node = reverse_curve(base_name,
                                                curve_from_mesh_edge)
            else:
                l_cvs = list(cvs)
            tmp_curves.append(tmp_curve)

        if not output_node:
            raise RuntimeError(f'Expected output_node, got: {output_node}')

        connect_attributes(f'{output_node}.oc', f'{loft}.ic[{i}]')

    if tmp_curves and delete_tmp_curves:
        cmds.select(clear=True)
        cmds.delete(tmp_curves)

    # rivet_item = create.create_items(
    #     transform_type=transform_type,
    #     shape_type=shape_type,
    #     shape_preset=shape_preset,
    #     shape_direction=shape_direction,
    #     name=base_name)

    rivet_xform = dag_node(transform_type=transform_type,
                           shape_type=shape_type,
                           shape_preset=shape_preset,
                           shape_direction=shape_direction,
                           name=base_name)
    rivet_xform = str(rivet_xform)

    # get settings
    point_on_surface_info = create_node(MayaDgType.POINT_ON_SURFACE_INFO,
                                        core_name=base_name,
                                        naming_convention=naming_convention)
    if ref_position_item:
        if not cmds.objExists(ref_position_item):
            raise ValueError('Expected an existing ref position item, got: '
                             f'{ref_position_item=}')
        settings_dict = get_position_settings(loft, ref_position_item)
        tan_attr, up_vector = get_orient_settings(point_on_surface_info,
                                                  ref_position_item)
    else:
        default_value = .5
        settings_dict = {'parameterU': default_value,
                         'parameterV': default_value,
                         'turnOnPercentage': 1}
        tan_attr = f'{point_on_surface_info}.tangentV'  # default tangent
        up_vector = (0, 0, 1)  # default up_vector

    aim_constraint = create_aim_constraint(rivet_xform, base_name,
                                           shape_direction, up_vector)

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
    cmds.connectAttr(f'{point_on_surface_info}.n',
                     f'{aim_constraint}.tg[0].tt')
    cmds.connectAttr(tan_attr, f'{aim_constraint}.wu')

    cmds.select(rivet_xform, replace=True)

    return rivet_xform


def _is_twisted(cvs, l_cvs) -> bool:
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


@undoable
def link_to_rivet_on_plane(
        aim_axis: Vector3, xforms: List[str],
        rig_mode: RigModeName=RigModeName.HIERARCHY) \
        -> Dict[str, Dict[str, str]]:
    """
    for each transform node:
    - create a plane with the ame world matrix
    - stick a rivet at its center
    - link (using rig_mode Hierarchy or ParentConstraint) the xforms to
    their corresponding rivet.

    Returns:
        Dict

    Raises:
        NotImplementedError: if RigMode is different from HIERARCHY or
        PARENT_CONSTRAINT.
    """
    check_types(xforms, str, 'xforms')
    LOGGER.info(f'plane_normal: {aim_axis}')
    rivet_and_plane_dict = {}
    for xform in xforms:
        plane_xform = create_plane(aim_axis, xform)
        edges = cmds.ls(f'{plane_xform}.e[0]', f'{plane_xform}.e[3]')
        rivet = create_rivet(edges, shape_direction=aim_axis,
                             ref_position_item=xform, name=plane_xform)

        if rig_mode is RigModeName.HIERARCHY:
            cmds.parent(xform, rivet)
        elif rig_mode is RigModeName.PARENT_CONSTRAINT:
            cmds.parentConstraint(rivet, xform, mo=True)
        else:
            raise NotImplementedError(f'rig_mode: {rig_mode} is not yet '
                                      f'supported.')

        rivet_and_plane_dict[xform] = {'rivet': rivet, 'plane': plane_xform}
    return rivet_and_plane_dict
