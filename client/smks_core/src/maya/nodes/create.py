# Maya
from maya import cmds

# Pymel
from pymel import core as pm
from pymel.core import PyNode
from pymel.core.nodetypes import Transform, DagNode, Shape, Joint

from smks_core.src.maya.maths.data_formats import check_matrix_is_valid
# Core
from smks_core.src.smks_utils.colors import Color
from smks_core.src.smks_utils.colors import AxisColor
from smks_core.src.exceptions import TransformError
from smks_core.src.smks_utils.logging.constants import SPACE
from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.smks_utils.maths import Vector3

from smks_core.src.maya.rigging.constants import (DEFAULT_CONTROLLER,
                                                  DEFAULT_AIM_AXIS,
                                                  DEFAULT_TRANSFORM_TYPE)
from smks_core.src.smks_utils.python import check_type

# Core - Maya
from smks_core.src.maya.decorators import undoable

# Core - Maya - Naming Conventions
from smks_core.src.maya.naming_conventions.constants import (
    DEFAULT_NAMING_CONVENTION)
from smks_core.src.maya.naming_conventions.maya_naming_convention import (
    MayaNamingConvention)
from smks_core.src.maya.naming_conventions.enums import DefaultNames
from smks_core.src.maya.naming_conventions.utils import (
    get_core_name_for_i_in_list)


# Core - Maya - Nodes - Dag - Shapes
from smks_core.src.maya.nodes.dag.shapes.colors.utils import (set_color,
                                                              set_color_index,
                                                              get_color)
from smks_core.src.maya.nodes.dag.shapes.create.pymel import (
    create_surface_shape)
from smks_core.src.maya.nodes.dag.shapes.get.cmds import get_line_width
from smks_core.src.maya.nodes.dag.shapes.nurbs import set_shape_line_width
from smks_core.src.maya.nodes.dag.shapes.nurbs_curves.presets.constants\
    import AXIS_TO_ROTATION_DICT, DEFAULT_ORIENTATION
from smks_core.src.maya.nodes.dag.shapes.utils import (scale_shapes,
                                                       delete_item_shapes,
                                                       rotate_shapes)
from smks_core.src.maya.nodes.dag.shapes.nurbs_curves.presets.utils import (
    get_shape_dicts)
from smks_core.src.maya.nodes.dag.shapes.constants import DEFAULT_LINE_WIDTH

from smks_core.src.maya.nodes.dag.shapes.enums import MayaShapeType
from smks_core.src.maya.nodes.dag.shapes.nurbs_curves.presets.enums import (
    ShapePreset)

# Core - Maya - Nodes - Rigging
from smks_core.src.maya.nodes.rigging.enums import RigDagType

from smks_core.src.maya.nodes.rigging.tools import (get_transform_type,
                                                    get_shape_type)
from smks_core.src.maya.nodes.xforms.constants import (
    MAYA_IDENTITY, DEFAULT_SCALE, DEFAULT_ALWAYS_DRAW_ON_TOP_STATE,
    PM_TRANSFORM_TYPES)

# Core - Maya - Nodes - Xforms
from smks_core.src.maya.nodes.xforms.cmds import TRANSFORM_TYPES
from smks_core.src.maya.nodes.xforms.enums import MayaXform
from smks_core.src.maya.nodes.xforms.rotate_orders import (
    RotateOrder, set_transform_rotate_order)

# Core - Maya - Pymel
from smks_core.src.maya.pymel.virtual_instances.get import get_pymel_item



def check_name_is_dry(dry_node_name: str):
    check_type(dry_node_name, str, 'dry_node_name')
    existing_nodes = cmds.ls(dry_node_name)
    assert not existing_nodes, (f'Expected no existing node, got: '
                                f'{existing_nodes}')


def check_names_are_dry(dry_node_names: list[str]):
    for dry_node_name in dry_node_names:
        check_name_is_dry(dry_node_name)


def dag_node(name: str='new_item#',
             rig_dag_type: RigDagType=None,
             transform_type: MayaXform=None,
             shape_type: MayaShapeType=None,
             parent: Transform | str=None,
             matrix: list[float]=MAYA_IDENTITY,
             scale: Vector3=DEFAULT_SCALE,
             shape_preset: ShapePreset=DEFAULT_CONTROLLER,
             shape_direction: Vector3=DEFAULT_AIM_AXIS,
             always_on_top: bool=DEFAULT_ALWAYS_DRAW_ON_TOP_STATE,
             line_width: float=-1,
             rotate_order: RotateOrder=RotateOrder.XYZ,
             inverse_scale: bool=True,
             dry: bool=False) -> DagNode | list[str]:
    # Check inputs ############################################################
    if not rig_dag_type and not transform_type and not parent:
        raise TransformError(f'Expected either a rig_dag_type, a '
                             f'transform_type or a parent, got: '
                             f'{transform_type}, {parent}.')
    if not transform_type:
        if rig_dag_type:
            transform_type = get_transform_type(rig_dag_type)
        else:
            transform_type = DEFAULT_TRANSFORM_TYPE

    if not shape_type and rig_dag_type:
        shape_type = get_shape_type(rig_dag_type)

    check_type(transform_type, MayaXform, 'transform_type')

    if shape_type:
        check_type(shape_type, MayaShapeType, 'shape_type')

    # Create transform ####################################################
    transform = None
    if transform_type:
        if dry:
            transform = name
            check_name_is_dry(transform)
            shape_name = f'{name}Shape'
            check_name_is_dry(shape_name)
        else:
            transform = _create_transform(transform_type, name=name,
                                          parent=parent,
                                          rotate_order=rotate_order,
                                          inverse_scale=inverse_scale)

            # Make sure that the created transform is one of the expected types
            assert pm.objectType(transform) in (MayaXform.TRANSFORM.value,
                                                MayaXform.JOINT.value)
        if matrix and not dry:
            check_matrix_is_valid(matrix)
            pm.xform(transform, ws=True, matrix=matrix)
    elif parent:
        if dry:
            check_type(parent, str, 'parent')
        else:
            transform = get_pymel_item(parent)
            if not isinstance(transform, PM_TRANSFORM_TYPES):
                raise TypeError(f'Expected a ref_transform of type '
                                f'{TRANSFORM_TYPES}, got {transform.type()})')
    else:
        raise RuntimeError('Unable to define transform')

    # Create Shapes #######################################################
    shapes = []
    if shape_type and transform:
        if dry:
            shape_name = f'{name}Shape'
            check_name_is_dry(shape_name)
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


def create_controller(
        core_name=DefaultNames.CONTROLLER,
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
        dry: bool=False) -> DagNode | list[str]:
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
        assert  isinstance(dag_node_result, DagNode)
        return dag_node_result


def create_sys_controller(
        core_name='new_sys_controller#',
        rig_dag_type: RigDagType=RigDagType.SYS_CONTROLLER,
        matrix=MAYA_IDENTITY,
        naming_convention: MayaNamingConvention=DEFAULT_NAMING_CONVENTION,
        parent=None,
        side=None,
        extra_part: str=None,
        scale=DEFAULT_SCALE,
        shape_direction=DEFAULT_AIM_AXIS,
        shape_preset: ShapePreset=DEFAULT_CONTROLLER,
        line_width:float=-1,
        rotate_order: RotateOrder=RotateOrder.XYZ,
        transform_type=DEFAULT_TRANSFORM_TYPE):
    """
    Return a new controller item
    """
    name = naming_convention.get_name(core_name=core_name,
                                      item_type=rig_dag_type, side=side,
                                      extra_part=extra_part)
    return dag_node(name=name,rig_dag_type=rig_dag_type, parent=parent,
                    matrix=matrix, scale=scale,
                    shape_direction=shape_direction, shape_preset=shape_preset,
                    transform_type=transform_type, line_width=line_width,
                    rotate_order=rotate_order)


def create_preset_curve(core_name='new_preset_curve#',
                        rig_dag_type: RigDagType=RigDagType.NURBS_CURVE,
                        matrix=MAYA_IDENTITY,
                        naming_convention=DEFAULT_NAMING_CONVENTION,
                        parent=None, side=None, extra_part='',
                        scale=DEFAULT_SCALE,
                        shape_direction=DEFAULT_AIM_AXIS,
                        shape_preset=DEFAULT_CONTROLLER,
                        transform_type=DEFAULT_TRANSFORM_TYPE):
    """
    Return a new nurbsCurve item
    """
    name = naming_convention.get_name(core_name=core_name,
                                      item_type=rig_dag_type, side=side,
                                      extra_part=extra_part)
    return dag_node(name=name, rig_dag_type=rig_dag_type, parent=parent,
                    matrix=matrix, scale=scale,
                    shape_direction=shape_direction, shape_preset=shape_preset,
                    transform_type=transform_type)


@undoable
def preset_curves(core_names: list, matrices: list=None,
                  naming_convention=DEFAULT_NAMING_CONVENTION,
                  parents: list = None, side=None, scale=DEFAULT_SCALE,
                  shape_direction: list=DEFAULT_AIM_AXIS,
                  shape_preset: ShapePreset=DEFAULT_CONTROLLER,
                  transform_type: MayaXform=DEFAULT_TRANSFORM_TYPE):
    """
    Return a new nurbsCurve item
    """
    valid_core_names_types = (list, tuple)
    if not isinstance(core_names, valid_core_names_types):
        raise TypeError(f'Expected core_names of type '
                        f'{valid_core_names_types}, got {type(core_names)}.')

    transforms = []
    if matrices:
        # Creating new transforms with shapes at specified locations (matrices)
        LOGGER.info(f'Using provided {len(matrices)} matrices...')

        if matrices and not transform_type:
            raise ValueError(f'Expected a transform_type with matrices, '
                             f'got {transform_type}.')

        # Looping on matrices
        for i, matrix in enumerate(matrices):
            core_name = get_core_name_for_i_in_list(i, core_names)
            new_transform = create_preset_curve(
                    core_name=core_name, matrix=matrix,
                    naming_convention=naming_convention, parent=None,
                    side=side, scale=scale, shape_direction=shape_direction,
                    shape_preset=shape_preset,
                    transform_type=DEFAULT_TRANSFORM_TYPE)
            transforms.append(new_transform)
    else:
        if transform_type is None:
            transform_type = DEFAULT_TRANSFORM_TYPE
        if parents:
            # Creating new transforms and shapes
            # Looping on parents
            for i, parent in enumerate(parents):
                core_name = get_core_name_for_i_in_list(i, core_names)
                new_transform = create_preset_curve(
                        core_name=core_name, matrix=MAYA_IDENTITY,
                        naming_convention=naming_convention, parent=parent,
                        side=side, scale=scale,
                        shape_direction=shape_direction,
                        shape_preset=shape_preset,
                        transform_type=transform_type)
                transforms.append(new_transform)
        else:
            LOGGER.warning(f'parents: {parents}')
            if core_names:
                for i, core_name in enumerate(core_names):
                    new_transform = create_preset_curve(
                            core_name=core_name,
                            matrix=MAYA_IDENTITY,
                            naming_convention=naming_convention,
                            parent=parent,
                            side=side, scale=scale,
                            shape_direction=shape_direction,
                            shape_preset=shape_preset,
                            transform_type=transform_type)
                    transforms.append(new_transform)
            else:
                raise RuntimeError('Unexpected transform creation mode')
    if not transforms:
        raise RuntimeError('No transform created.')
    return transforms


def create_shape(shape_type: MayaShapeType,
                 transform: Transform | str,
                 shape_preset: ShapePreset=DEFAULT_CONTROLLER,
                 shape_direction: Vector3=DEFAULT_AIM_AXIS,
                 scale: Vector3=DEFAULT_SCALE,
                 name='new_shape#',
                 always_on_top: bool=DEFAULT_ALWAYS_DRAW_ON_TOP_STATE,
                 line_width: float=DEFAULT_LINE_WIDTH,
                 dry: bool=False) -> list[Shape] | list[str]:

    if dry:
        check_name_is_dry(f'{name}Shape')
    else:
        check_type(transform, Transform, 'transform')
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
                new_shapes.extend(shapes)
                assert not cmds.ls(new_shapes)
                continue

            pymel_shapes = map(pm.PyNode, shapes)
            new_shapes.extend(pymel_shapes)

    else:
        shape_name = f'{name}Shape'
        if dry:
            new_shapes.append(shape_name)
            check_names_are_dry(new_shapes)
        else:
            new_shape = pm.createNode(shape_type.value, p=transform,
                                      name=shape_name)
            new_shapes.append(new_shape)

    if new_shape and shape_type is MayaShapeType.NURBS_SURFACE:
        create_surface_shape(shape=new_shape, shape_preset=shape_preset,
                             scale=scale)

    if dry:
        check_names_are_dry(new_shapes)

    return new_shapes


def create_curve_shape(shape_dict: dict, transform: str,
                       shape_direction=DEFAULT_AIM_AXIS,
                       scale=DEFAULT_SCALE,
                       name='new_curve_shape#',
                       always_on_top: bool=DEFAULT_ALWAYS_DRAW_ON_TOP_STATE,
                       line_width: float=DEFAULT_LINE_WIDTH,
                       dry: bool=False) -> list:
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
    shape_name = f'{name}Shape'
    if dry:
        return [shape_name, ]

    _line_width = shape_dict.pop('lineWidth', None)  # remove lindWidth data
    override_color = shape_dict.pop('overrideColor', None)
    override_color_rgb = shape_dict.pop('overrideColorRGB', None)
    override_rgb_colors = shape_dict.pop('overrideRGBColors', None)
    override_enabled = shape_dict.pop('overrideEnabled', None)

    transform_name = f'{name}_tmp'
    tmp_transform = cmds.curve(name=transform_name, **shape_dict)
    tmp_transform_name = f'{tmp_transform}'
    set_lib_curve_direction(tmp_transform, shape_direction)

    scale_shapes(tmp_transform, scale)
    tmp_shapes = _get_shapes_from_transform(tmp_transform_name)

    _parent_shapes_to_transform(tmp_shapes, transform)
    _delete_tmp_transform(tmp_transform_name)

    shapes = _get_shapes_from_transform(transform)
    for s, shape in enumerate(shapes):
        if override_color:
            set_color(shape, override_color)
        if override_color_rgb:
            set_color(shape, Color(*override_color_rgb))
        if always_on_top:
            cmds.setAttr(f'{shape}.alwaysDrawOnTop', always_on_top)
        if line_width is not None:
            cmds.setAttr(f'{shape}.lineWidth', line_width)
        if len(shapes) == 1:
            valid_shape_name = shape_name
        else:
            valid_shape_name = f'shape_name{s+1}'
        cmds.rename(shape, valid_shape_name)

    return _get_shapes_from_transform(transform)  # return renamed shapes.


def create_axes_locator_shape(transform: Transform | str,
                              scale: Vector3=DEFAULT_SCALE,
                              dry: bool=False) -> list[Shape, str]:
    """
    Create and parent a triple coloured locator shape to given transform
    Args:
        transform: transform that will be the parent of the new shapes.
        scale: scale value
        dry: Set to True to only return shape names without creating them.
        Defaults to False.

    Returns:
        new shapes
    """
    # color_dict = {'x': PrefColor.WARM_RED.value,
    #               'y': PrefColor.MODERN_GREEN.value,
    #               'z': PrefColor.COOL_BLUE.value}

    new_shapes = []
    for axis in 'xyz':
        if dry:
            transform_name = transform
        else:
            transform_name = transform.shortName()
        name = f'{transform_name}_{axis}'

        if dry:
            new_shapes.append(name)
            continue

        new_axis_shapes = create_shape(shape_type=MayaShapeType.LOCATOR,
                                       transform=transform, scale=scale,
                                       name=name, dry=dry)

        if len(new_axis_shapes) > 1:
            raise IndexError(f'Expected only one new_axis_shape, got '
                             f'{len(new_axis_shapes)}.')
        new_shape = new_axis_shapes[0]
        new_shape.localScale.set(0, 0, 0)
        cmds.setAttr(f'{new_shape}.localScale{axis.upper()}',
                     1)
        name_shape_name = f'{new_shape}'
        # color = color_dict.get(axis)
        color = AxisColor[axis.upper()].value
        set_color(name_shape_name, color)
        new_shapes.append(new_shape)
    return new_shapes


def set_shape_color(shape: str, color: int):
    if color:
        if isinstance(color, int):
            set_color_index(shape, color)


def set_shape_name(shape, name):
    pm.rename(shape, name)


def _check_transform_has_no_shape(transform: str):
    """
    Make sure that transform has no shape left, and no children whatsoever.
    Args:
        transform: transform to check.

    Raises:
        AssertError: if transform has shapes or children of any kind.
    """
    # remaining_shapes = transform.getShapes()
    remaining_shapes = _get_shapes_from_transform(transform)

    # relatives = transform.listRelatives(ad=True)
    relatives = cmds.listRelatives(transform, ad=True)

    assert not remaining_shapes, (
        f'temporary transform new_curve_transform {transform} '
        f'still has remaining shapes: {remaining_shapes}.')
    assert not relatives, (f'temporary transform new_curve_transform '
                           f'{transform} has unexpected '
                           f'relatives: {relatives}.')


def add_nurbs_curve_shape_to_item(
        item: Transform,
        naming_convention=DEFAULT_NAMING_CONVENTION,
        scale=DEFAULT_SCALE,
        shape_direction= DEFAULT_AIM_AXIS,
        shape_preset=DEFAULT_CONTROLLER,
        replace: bool=False):
    LOGGER.info(f'item: {item}')
    # new_curve_transforms = preset_curves(core_names=[], matrices=[],
    #                                      naming_convention=naming_convention,
    #                                      parents=items, side=None, scale=scale,
    #                                      shape_direction=shape_direction,
    #                                      shape_preset=shape_preset,
    #                                      transform_type=None)
    new_curve_transform = create_preset_curve(
            naming_convention=naming_convention,
            scale=scale,
            shape_direction=shape_direction,
            shape_preset=shape_preset)
    new_curve_transform_name = f'{new_curve_transform}'
    LOGGER.info(f'new_curve_transform: {new_curve_transform_name}')

    color = get_color(item)
    LOGGER.info(f'color: {color}')
    if isinstance(color, (list, tuple)):  # assume item has one color.
        raise NotImplementedError('Please implement multi shapes feature.')

    try:
        line_width = get_line_width(item)
    except ValueError as e:
        LOGGER.warning(f'Unable to get lineWidth from {item=}: {e}')
        line_width = -1

    if replace:
        delete_item_shapes(item)

    shapes = _get_shapes_from_transform(new_curve_transform_name)
    _parent_shapes_to_transform(shapes, f'{item}')
    for i, shape in enumerate(shapes):
        set_shape_color(shape, color)
        set_shape_line_width(shape, line_width)
        set_shape_name(shape, f'{item.nodeName()}{i + 1}Shape')

    _check_transform_has_no_shape(new_curve_transform_name)
    _delete_tmp_transform(new_curve_transform_name)


@undoable
def update_with_nurbs(items, replace=False,
                      naming_convention=DEFAULT_NAMING_CONVENTION,
                      scale=DEFAULT_SCALE, shape_direction=DEFAULT_AIM_AXIS,
                      shape_preset=DEFAULT_CONTROLLER):
    check_type(items, list, 'items')

    for item in items:
        add_nurbs_curve_shape_to_item(item,
                                      naming_convention=naming_convention,
                                      scale=scale,
                                      shape_direction=shape_direction,
                                      shape_preset=shape_preset,
                                      replace=replace)


    LOGGER.debug(f'{SPACE}updated {len(items)} items.')
    LOGGER.debug(f'{SPACE}results: {items}')
    return items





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


# region Private Functions
def _nodes_are_joints(nodes: list[PyNode]):
    return all([isinstance(_, Joint) for _ in nodes])


def _create_transform(transform_type: MayaXform,
                      name: str=DefaultNames.TRANSFORM,
                      parent: Transform=None,
                      rotate_order: RotateOrder=RotateOrder.XYZ,
                      inverse_scale: bool=True):
    """Create a transform node with the given transform type and name. If
    both new_transform and parent are joints, automatically connect parent's
    scale into new_transform's inverseScale attribute."""

    new_transform = pm.createNode(transform_type.value, name=name,
                                  parent=parent)
    LOGGER.info(f'inverse_scale: {inverse_scale}')

    nodes_are_joints = _nodes_are_joints([new_transform, parent])
    if inverse_scale and nodes_are_joints:
        try:
            pm.connectAttr(parent.scale, new_transform.inverseScale)
        except Exception as e:
            LOGGER.warning(str(e))

    if not inverse_scale and nodes_are_joints:
        connections = pm.listConnections(new_transform.inverseScale, s=True,
                                         d=False, p=True)
        LOGGER.info(f'{new_transform} inverseScale connections: {connections}')
        if connections:
            LOGGER.warning(f'{new_transform} has incomming inverseScale '
                           f'connections: {connections}')
            LOGGER.warning('Disconnecting them.')
            new_transform.inverseScale.disconnect()

        connections = pm.listConnections(new_transform.inverseScale, s=True,
                                         d=False, p=True)
        LOGGER.info(f'{new_transform} inverseScale connections: {connections}')

    set_transform_rotate_order(f'{new_transform}', rotate_order)
    return new_transform

def _delete_tmp_transform(tmp_transform_name: str):
    cmds.select(clear=True)
    pm.delete(tmp_transform_name)


def _get_shapes_from_transform(transform: str) -> list[str]:
    return cmds.listRelatives(transform, c=True, shapes=True)


def _parent_shapes_to_transform(shapes: list[str], transform: str):
    cmds.select(clear=True)
    cmds.parent(shapes, transform, relative=True, s=True)
# endregion
