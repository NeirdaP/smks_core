# Maya
from maya import cmds, mel

# Core - Exception
from smks_core.src.exceptions import TransformError

# Core - Utils
from smks_core.src.smks_utils.colors import Color
from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.smks_utils.maths import Vector3
from smks_core.src.smks_utils.python import check_type

# Core - Maya
from smks_core.src.maya.naming_conventions import DefaultNames

from smks_core.src.maya.core.maths_utils import check_matrix_is_valid

from smks_core.src.maya.core.nodes.create import (get_shapes_from_transform,
                                                  parent_shapes_to_transform,
                                                  delete_tmp_transform)
from smks_core.src.maya.core.nodes.exceptions import MayaNodeTypeError
from smks_core.src.maya.core.nodes.naming.homonyms import check_homonyms
from smks_core.src.maya.core.nodes.naming.utils import resolve_shape_name
from smks_core.src.maya.core.nodes.rigging.tools import (get_transform_type,
                                                         get_shape_type,
                                                         object_type)
from smks_core.src.maya.core.nodes.utils import (ensure_names_are_dry,
                                                 ensure_name_is_dry)
from smks_core.src.maya.core.nodes.xforms import MAYA_IDENTITY, RotateOrder
from smks_core.src.maya.core.nodes.xforms.cmds import (set_world_matrix,
                                                       get_world_matrix)
from smks_core.src.maya.core.nodes.xforms.constants import (
    DEFAULT_SCALE, DEFAULT_ALWAYS_DRAW_ON_TOP_STATE)
from smks_core.src.maya.core.nodes.xforms.enums import MayaXform
from smks_core.src.maya.core.nodes.xforms.rotate_orders import (
    set_transform_rotate_order)

from smks_core.src.maya.rigging.constants import (DEFAULT_CONTROLLER,
                                                  DEFAULT_AIM_AXIS,
                                                  DEFAULT_TRANSFORM_TYPE)

# Local
from .enums import RigDagType
from .shapes.colors.utils import set_color
from .shapes.constants import (DEFAULT_LINE_WIDTH, SHAPE_TYPES,
                               DEFORMABLE_TYPES, COMPONENT_NAMES)
from .shapes.enums import MayaShapeType
from .shapes.nurbs_curves.presets import ShapePreset
from .shapes.nurbs_curves.presets.constants import (AXIS_TO_ROTATION_DICT,
                                                    DEFAULT_ORIENTATION)
from .shapes.nurbs_curves.presets.utils import get_shape_dicts


def create_plane(aim_axis, xform) -> str:
    plane_xform, node = cmds.polyPlane(axis=aim_axis, subdivisionsWidth=1,
                                       subdivisionsHeight=1,
                                       n=f'{xform}_rivet_geo')
    set_world_matrix(plane_xform, get_world_matrix(xform))
    return plane_xform


def get_anims_controllers() -> list[str]:
    """
    Returns:
        A list of every transform or joint node which name ends with "_anim".
    """
    return cmds.ls('*_anim',
                   type=(MayaXform.TRANSFORM.value, MayaXform.JOINT.value))


def validate_inputs(rig_dag_type, transform_type, parent):
    if not rig_dag_type and not transform_type and not parent:
        raise TransformError(f'Expected either a rig_dag_type, a '
                             f'transform_type or a parent, got: '
                             f'{transform_type}, {parent}.')


def get_valid_transform_type(transform_type: MayaXform,
                             rig_dag_type: RigDagType) -> MayaXform:
    if not transform_type:
        if rig_dag_type:
            transform_type = get_transform_type(rig_dag_type)
        else:
            transform_type = DEFAULT_TRANSFORM_TYPE
    check_type(transform_type, MayaXform, 'transform_type')
    return transform_type


def get_valid_shape_type(shape_type, rig_dag_type) -> MayaShapeType:
    if not shape_type and rig_dag_type:
        shape_type = get_shape_type(rig_dag_type)

    if shape_type:
        check_type(shape_type, MayaShapeType, 'shape_type')
    return shape_type


def validate_transform(transform: str):
    """Make sure that the created transform is one of the expected types"""
    assert cmds.objectType(transform) in (MayaXform.TRANSFORM.value,
                                          MayaXform.JOINT.value)


def get_shape_atomic_components(shape: str):
    """Get Shape Atomic Component."""

    if not check_homonyms(shape):
        return []

    object_type = cmds.objectType(shape)
    if not object_type in DEFORMABLE_TYPES:
        raise MayaNodeTypeError(f'Expected a shape, got: {shape} of type: '
                                f'{object_type}.')
    component_name = COMPONENT_NAMES.get(object_type)
    if not component_name:
        raise TypeError(f'No component_name could be found for object_type: '
                        f'{object_type}')

    pattern = f'{shape}.{component_name}'

    atomic_components = cmds.ls(pattern, fl=True)
    return atomic_components


def get_atomic_components(items: list[str]) -> list[str]:
    """
    Get Atomic Components.

    returns a list of atomic components:
        - vertices (mesh),
        - lattice points (lattice),
        - control vert (nurbs)
    from selected items (which can be components or objects)
    """
    check_type(items, (list, tuple), 'items')
    # Convert Items into vertices
    stored_selection = cmds.ls(sl=True)

    if not items:
        raise RuntimeError('No items provided to get atomic components from.')

    plural = 's' if len(items) > 1 else ''
    import logging
    atomic_components = []
    for item in items:
        item = str(item)
        if '.' in item:
            cmds.select(item, replace=True)
            if '.e' in item or '.f' in item:
                mel.eval('ConvertSelectionToVertices;')
            atomic_components.extend(cmds.ls(sl=True, fl=True))
            cmds.select(clear=True)
        else:
            # item_type = pm.objectType(item)
            if object_type(item) in MayaXform:
                shapes = cmds.listRelatives(
                    item, shapes=True, fullPath=True, noIntermediate=True)
                for shape in shapes:
                    shape_type = cmds.objectType(shape)
                    if not shape_type in SHAPE_TYPES:
                        raise MayaNodeTypeError('Expected shape type of '
                                                f'type: {SHAPE_TYPES}, '
                                                f'got: {shape_type}.')
                    if shape_type == 'locator':
                        atomic_components.append(item)
                    else:
                        atomic_components.extend(
                            get_shape_atomic_components(shape))
            else:
                atomic_components.extend(get_shape_atomic_components(item))

    atomic_components_list = []
    for component in atomic_components:
        if component not in atomic_components_list:
            atomic_components_list.append(component)

    cmds.select(stored_selection, replace=True)
    LOGGER.setLevel(logging.INFO)
    return atomic_components


def scale_shapes(transform: str, scale: Vector3=(1, 1, 1)):
    """Scale Shapes."""
    if not cmds.objExists(transform):
        raise RuntimeError(f"Given item {transform} doesn't exist")
    components = get_atomic_components([transform])
    cmds.select(clear=True)
    sx, sy, sz = scale
    cmds.scale(components, scale)


def rotate_shapes(item, rotation: Vector3=(0, 0, 0)):
    """Rotate Shapes."""
    components = get_atomic_components([item])
    cmds.xform(components, rotation=rotation)


def set_lib_curve_direction(transform: str, direction):
    """Set lib curve direction."""
    assert cmds.objectType(transform) in (MayaXform.TRANSFORM.value,
                                          MayaXform.JOINT.value)
    LOGGER.debug(f'direction: {direction}')
    rotation_dict = AXIS_TO_ROTATION_DICT
    LOGGER.debug(f'rotation_dict: {rotation_dict}')
    rotation = AXIS_TO_ROTATION_DICT.get(tuple(direction), DEFAULT_ORIENTATION)
    LOGGER.debug(f'Rotating shapes of rotation value: {rotation} ...')
    rotate_shapes(item=transform, rotation=rotation)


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
    LOGGER.info(f'{shapes=}')

    delete_tmp_transform(tmp_transform_name)

    assert len(shapes) == 1
    shape = shapes[0]

    if override_color:
        set_color(shape, override_color)
    if override_color_rgb:
        set_color(shape, Color(*override_color_rgb))
    if always_on_top:
        cmds.setAttr(f'{shape}.alwaysDrawOnTop', always_on_top)
    if line_width is not None:
        cmds.setAttr(f'{shape}.lineWidth', line_width)

    LOGGER.info(f'Renaming {shape=} into {shape_name=}...')
    return cmds.rename(shape, shape_name)  # return renamed shape.


def create_surface_shape(shape, shape_preset, scale):
    NotImplemented()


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


def list_input_connections(attribute: str) -> list[str]:
    return cmds.listConnections(attribute, s=True, d=False, p=True)


def break_connections(attribute: str):
    connections = list_input_connections(attribute)
    LOGGER.info(f'{attribute} {connections=}')

    if connections:
        LOGGER.warning(f'{attribute} has {len(connections)} incoming '
                       f'connections. Disconnecting them.')
        for connection in connections:
            cmds.disconnectAttr(connection, attribute)

    connections = list_input_connections(attribute)
    LOGGER.info(f'{attribute} {connections=}')


def _nodes_are_joints(nodes: list[str]):
    return all([cmds.objectType(_) == MayaXform.JOINT.value for _ in nodes])


def set_inverse_scale(transform: str, parent: str, inverse_scale: bool):
    nodes_are_joints = _nodes_are_joints([transform, parent])
    if inverse_scale and nodes_are_joints:
        try:
            cmds.connectAttr(f"{parent}.scale",
                             f"{transform}.inverseScale")
        except Exception as e:
            LOGGER.warning(str(e))

    if not inverse_scale and nodes_are_joints:
        break_connections(f"{transform}.inverseScale")


def create_transform(transform_type: MayaXform,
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
            transform = create_transform(transform_type,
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
