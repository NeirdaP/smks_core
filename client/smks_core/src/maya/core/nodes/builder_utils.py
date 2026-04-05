from maya import cmds

# Core - Utils
from smks_core.src.smks_utils.colors import Color
from smks_core.src.smks_utils.linguistics import SideName
from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.smks_utils.maths import Vector3
from smks_core.src.smks_utils.python import check_type

# Core - Maya - Naming Conventions
from smks_core.src.maya.naming_conventions import (DefaultNames,
                                                   MayaNamingConvention,
                                                   DEFAULT_NAMING_CONVENTION)

# Maya - Rigging
from smks_core.src.maya.decorators import undoable
from smks_core.src.maya.rigging.constants import (DEFAULT_TRANSFORM_TYPE)
from smks_core.src.maya.core.defaults import (DEFAULT_CONTROLLER,
                                              DEFAULT_AIM_AXIS,
                                              DEFAULT_ALWAYS_DRAW_ON_TOP_STATE)
from smks_core.src.maya.core.nodes.dag.constants import (DEFAULT_SCALE,
                                                         MAYA_IDENTITY)
from smks_core.src.maya.core.maths_utils import (check_matrix_is_valid,
                                                 filter_fake_list_value)

# Local Relative Imports
from .attributes.connection_utils import connect_attributes
from .create import (get_shapes_from_transform, parent_shapes_to_transform,
                     delete_tmp_transform)
from .dag.shapes.constants import DEFAULT_LINE_WIDTH
from .dag.shapes.nurbs_curves.presets import ShapePreset
from .dag.shapes.nurbs_curves.presets.utils import get_shape_dicts
from .dag.transforms.enums import MayaXform
from .dag.shapes.enums import MayaShapeType
from .naming.utils import resolve_shape_name
from .node_types import get_maya_type
from .transform_utils import set_transform_rotate_order
from .dag.utils import (set_inverse_scale, validate_inputs, validate_transform,
                        set_lib_curve_direction, scale_shapes,
                        create_surface_shape)
from .dg import MayaDgType
from .enums import MayaNode
from .rigging_enums import RigDagType
from .type_utils import get_transform_type
from .utils import set_color
from .validator_utils import (get_valid_transform_type, get_valid_shape_type,
                              ensure_names_are_dry, ensure_name_is_dry)
from .attributes.enums import RotateOrder
from .xforms.utils import set_world_matrix, get_world_matrix


def get_maya_item_type(item_type: MayaNode | RigDagType):
    """
    Function that converts custom item_type (MayaNode, RigDagType) into a maya
    compatible node type string ('transform', 'joint').
    """
    if isinstance(item_type, RigDagType):
        item_type = get_transform_type(item_type)
    return item_type.value


def create_node(
        item_type: MayaNode | RigDagType | MayaDgType,
        core_name: str,
        side: SideName=None,
        extra_part=None,
        parent=None,
        naming_convention: MayaNamingConvention=DEFAULT_NAMING_CONVENTION) \
        -> str:
    node_name = naming_convention.compute_name(core_name, item_type, side=side,
                                               extra_part=extra_part)
    
    
    maya_item_type = get_maya_item_type(item_type)
    node = cmds.createNode(maya_item_type, name=node_name, parent=parent)
    assert isinstance(node, str), f'Expected str, got: {node=}'
    return node


def create_locator(
        core_name: str,
        parent: str=None,
        naming_convention: MayaNamingConvention=DEFAULT_NAMING_CONVENTION):
    transform = create_node(RigDagType.LOCATOR,  # create a transform node
                            core_name,
                            parent=parent,
                            naming_convention=naming_convention)
    shape = create_node(MayaShapeType.LOCATOR,  # add a locator shape
                        f"{core_name}Shape",
                        parent=transform)
    return transform


def create_transform(
        core_name: str,
        parent: str=None,
        naming_convention: MayaNamingConvention=DEFAULT_NAMING_CONVENTION):
    transform = create_node(MayaXform.TRANSFORM,  # create a transform node
                            core_name,
                            parent=parent,
                            naming_convention=naming_convention)
    return transform


def create_transform_tmp(transform_type: MayaXform,
                         name: str=DefaultNames.TRANSFORM,
                         parent: str | None=None,
                         rotate_order: RotateOrder=RotateOrder.XYZ,
                         inverse_scale: bool=True) -> str:
    """Create a transform node with the given transform type and name. If
    both new_transform and parent are joints, automatically connect parent's
    scale into new_transform's inverseScale attribute."""
    transform = cmds.createNode(transform_type.value, name=name, parent=parent)
    set_inverse_scale(transform, parent, inverse_scale)
    set_transform_rotate_order(transform, rotate_order)
    return transform


def create_joint(
        core_name: str,
        parent: str=None,
        naming_convention: MayaNamingConvention=DEFAULT_NAMING_CONVENTION):
    transform = create_node(MayaXform.JOINT,  # create a joint node
                            core_name,
                            parent=parent,
                            naming_convention=naming_convention)
    return transform


def create_point_on_curve_info(core_name: str,
        naming_convention: MayaNamingConvention=DEFAULT_NAMING_CONVENTION)\
        -> str:
    return create_node(MayaDgType.POINT_ON_CURVE_INFO, core_name,
                       naming_convention=naming_convention)


def create_distance_between(core_name: str,
        naming_convention: MayaNamingConvention=DEFAULT_NAMING_CONVENTION)\
        -> str:
    return create_node(MayaDgType.DISTANCE_BETWEEN, core_name,
                       naming_convention=naming_convention)


def get_distance_between_locators_attribute(locator_shape_a: str,
                                            locator_shape_b: str,
                                            core_name: str) -> str:
    """

    Args:
        locator_shape_a:
        locator_shape_b:
        core_name:

    Returns:

    """
    db = create_distance_between(core_name)
    connect_attributes(f"{locator_shape_a}.worldPosition[0]", f"{db}.point1")
    connect_attributes(f"{locator_shape_b}.worldPosition[0]", f"{db}.point2")
    return f"{db}.distance"


def create_controller(core_name=DefaultNames.CONTROLLER,
                      rig_dag_type: RigDagType=RigDagType.ANIM_CONTROLLER,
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
    name = naming_convention.compute_name(core_name=core_name,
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


def create_plane(aim_axis, xform) -> str:
    plane_xform, node = cmds.polyPlane(axis=aim_axis, subdivisionsWidth=1,
                                       subdivisionsHeight=1,
                                       n=f'{xform}_rivet_geo')
    set_world_matrix(plane_xform, get_world_matrix(xform))
    return plane_xform


def multiply_double_attributes(attr_1: float | int | str,
                               attr_2: float | int | str,
                               extra_part: str=None) -> tuple[str, str]:
    """
    Create a multDoubleLinear node to get the result of a multiplication
    between given attributes attr_1 and attr_2 and return the output attr.
    Args:
        attr_1:
        attr_2:
        extra_part:

    Returns:
        multiplication result attribute and multDoubleLinear node
    """
    mdl = create_node(MayaDgType.MULT_DOUBLE_LINEAR,'',
                      extra_part=extra_part)
    for i, input_obj in enumerate([attr_1, attr_2]):
        mdl_input_attr = f'{mdl}.input{i + 1}'
        if isinstance(input_obj, str):
            if not cmds.objExists(input_obj):
                raise ValueError(f'Expected an existing attribute, got: '
                                 f'{input_obj}')
            cmds.connectAttr(input_obj, mdl_input_attr)
        else:
            cmds.setAttr(mdl_input_attr, input_obj)

    return f'{mdl}.output', mdl


@undoable
def create_3_points_plane(items):
    """create a polyplane from 3 given items."""

    # items = cmds.ls(sl=True, fl=True)
    if not items:
        raise RuntimeError('Please provide 3 items.')
    if len(items) != 3:
        raise RuntimeError('Please provide 3 items.')

    for i, item in enumerate(items):
        if i == 0:
            matrix = cmds.xform(item, q=True, ws=True, matrix=True)
            plane_tr, plane_shape = cmds.polyPlane(sx=1, sy=1)
            cmds.polyMergeVertex('{}.vtx[2:3]'.format(plane_tr),
                               alwaysMergeTwoVertices=True)
            cmds.xform(plane_tr, ws=True, matrix=matrix)
        pos = cmds.xform(item, q=True, ws=True, t=True)

        vertex = '{}.vtx[{}]'.format(plane_tr, i)
        cmds.xform(vertex, ws=True, t=pos)

        LOGGER.info('{}: {}'.format(item, pos))


def dag_node(name: str='new_item#',
             rig_dag_type: RigDagType=None,
             transform_type: MayaXform=None,
             shape_type: MayaShapeType=None,
             parent: str | None=None,
             matrix: list[float]=MAYA_IDENTITY,
             scale: Vector3=DEFAULT_SCALE,
             shape_preset: ShapePreset=DEFAULT_CONTROLLER,
             shape_direction: Vector3=DEFAULT_AIM_AXIS,
             always_on_top: bool=DEFAULT_ALWAYS_DRAW_ON_TOP_STATE,
             line_width: float=-1,
             rotate_order: RotateOrder=RotateOrder.XYZ,
             inverse_scale: bool=True,
             dry: bool=False) -> str | list[str]:
    # Check inputs ############################################################
    validate_inputs(rig_dag_type, transform_type, parent)
    transform_type = get_valid_transform_type(transform_type, rig_dag_type)
    shape_type = get_valid_shape_type(shape_type, rig_dag_type)

    # Create transform ####################################################
    transform = None
    if transform_type:

        if dry:
            transform = name
            shape_name = f'{name}Shape'
            ensure_names_are_dry([transform, shape_name], dry)
        else:
            transform = create_transform_tmp(transform_type,
                                             name=name,
                                             parent=parent,
                                             rotate_order=rotate_order,
                                             inverse_scale=inverse_scale)

            validate_transform(transform)  # to remove later

        if matrix and not dry:
            check_matrix_is_valid(matrix)
            cmds.xform(transform, ws=True, matrix=matrix)
    elif parent:
        if dry:
            check_type(parent, str, 'parent')
        else:
            validate_transform(parent)
            transform = parent
    else:
        raise RuntimeError('Unable to define transform')

    # Create Shapes #######################################################
    shapes = []
    if shape_type and transform:
        ensure_name_is_dry(f'{name}Shape', dry)
        shapes.extend(create_shape(shape_type,
                                   transform=transform,
                                   shape_preset=shape_preset,
                                   shape_direction=shape_direction,
                                   scale=scale,
                                   name=transform,
                                   always_on_top=always_on_top,
                                   line_width=line_width,
                                   dry=dry))
    if dry:
        transform_and_shapes = [transform, ] + shapes
        return transform_and_shapes
    else:
        return transform


def create_curve_shape(shape_dict: dict,
                       transform: str,
                       shape_direction=DEFAULT_AIM_AXIS,
                       scale=DEFAULT_SCALE,
                       name: str='new_curve#',
                       always_on_top: bool=DEFAULT_ALWAYS_DRAW_ON_TOP_STATE,
                       line_width: float=DEFAULT_LINE_WIDTH,
                       dry: bool=False) -> str:
    """
    Create a curve shape
    Args:
        shape_dict:
        transform:
        shape_direction:
        scale:
        name:
        always_on_top:
        line_width:
        dry:

    Returns:
    """
    shape_name = resolve_shape_name(name)

    if dry:
        maya_shapes = cmds.ls(shape_name)
        assert not maya_shapes, (f'Expected no shape in dry mode, '
                                 f'found an existing shape: {shape_name=}.')
        return shape_name

    _line_width = shape_dict.pop('lineWidth', None)  # remove lindWidth data
    override_color = shape_dict.pop('overrideColor', None)
    override_color_rgb = shape_dict.pop('overrideColorRGB', None)
    override_rgb_colors = shape_dict.pop('overrideRGBColors', None)
    override_enabled = shape_dict.pop('overrideEnabled', None)

    tmp_transform_name = cmds.curve(name=f'{name}_tmp', **shape_dict)
    set_lib_curve_direction(tmp_transform_name, shape_direction)
    scale_shapes(tmp_transform_name, scale)
    tmp_shapes = get_shapes_from_transform(tmp_transform_name)

    shapes = parent_shapes_to_transform(tmp_shapes, transform)

    delete_tmp_transform(tmp_transform_name)

    assert len(shapes) == 1
    shape = shapes[0]

    if override_color:
        set_color(shape, override_color)
    if override_color_rgb:
        set_color(shape, Color(*override_color_rgb))
    if always_on_top:
        # cmds.setAttr(f'{shape}.alwaysDrawOnTop', always_on_top)
        set_draw_on_top(shape, always_on_top)
    if line_width is not None:
        # cmds.setAttr(f'{shape}.lineWidth', line_width)
        set_line_width(shape, line_width)
    return cmds.rename(shape, shape_name)  # return renamed shape.


def set_draw_on_top(shape: str, state: bool):
    cmds.setAttr(f'{shape}.alwaysDrawOnTop', state)


def set_line_width(shape: str, value: float):
    cmds.setAttr(f'{shape}.lineWidth', value)

def set_shapes_line_width(transform: str, value: float):
    shapes = get_shapes_from_transform(transform)
    for shape in shapes:
        set_line_width(shape, value)


def create_shape(shape_type: MayaShapeType,
                 transform: str,
                 shape_preset: ShapePreset=DEFAULT_CONTROLLER,
                 shape_direction: Vector3=DEFAULT_AIM_AXIS,
                 scale: Vector3=DEFAULT_SCALE,
                 name='new_shape#',
                 always_on_top: bool=DEFAULT_ALWAYS_DRAW_ON_TOP_STATE,
                 line_width: float=DEFAULT_LINE_WIDTH,
                 dry: bool=False) -> list[str]:
    if dry:
        ensure_name_is_dry(f'{name}Shape', dry)
    else:
        check_type(transform, str, 'transform')
        check_type(shape_type, MayaShapeType, 'shape_type')

    new_shape = None
    new_shapes = []

    if shape_type is MayaShapeType.NURBS_CURVE:
        if not shape_preset:
            raise ValueError(f"A shape preset is mandatory with '{shape_type}'"
                             f" shape type.")
        shape_dicts = get_shape_dicts(shape_preset)
        if not shape_dicts:
            raise NameError(f'No shape_dict were found from shape_preset name:'
                            f' {shape_preset}')
        for i, shape_dict in enumerate(shape_dicts):
            shapes = create_curve_shape(shape_dict=shape_dict,
                                        transform=f'{transform}',
                                        shape_direction=shape_direction,
                                        scale=scale,
                                        always_on_top=always_on_top,
                                        line_width=line_width,
                                        name=f'{name}_{i + 1}',
                                        dry=dry)
            if dry:
                new_shapes.append(shapes)
                maya_shapes = cmds.ls(new_shapes)
                assert not maya_shapes, (f'Expected no shape in dry mode, '
                                         f'got: {maya_shapes=}.')
            else:
                pymel_shapes = cmds.ls(shapes, type=shape_type.value)
                assert pymel_shapes, (f'Expected pymel_shapes, got: '
                                      f'{pymel_shapes=}.')
                new_shapes.extend(pymel_shapes)

    else:
        shape_name = f'{name}Shape'
        if dry:
            ensure_name_is_dry(shape_name, dry)
            new_shapes.append(shape_name)
        else:
            new_shape = cmds.createNode(shape_type.value, p=transform,
                                        name=shape_name)
            new_shapes.append(new_shape)

    if new_shape and shape_type is MayaShapeType.NURBS_SURFACE:
        create_surface_shape(shape=new_shape, shape_preset=shape_preset,
                             scale=scale)

    ensure_names_are_dry(new_shapes, dry)

    return new_shapes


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


def get_geometry_nearest_uv(
        input_geometry: str, ref_position_item: str,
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
    input_world_position = cmds.xform(ref_position_item, query=True, ws=True,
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
