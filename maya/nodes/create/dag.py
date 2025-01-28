from typing import List, Tuple, Union

from maya import cmds
from pymel import core as pm
from pymel.core.nodetypes import Transform, DagNode, Locator, Shape

from smks_core.exceptions import TransformError
from smks_core.logging import LOGGER, SPACE, get_
from smks_core.maya.decorators import undoable
from smks_core.maya.display import set_color, get_color, set_color_index
from smks_core.maya.naming_conventions.constants import (
    DEFAULT_NAMING_CONVENTION)
from smks_core.maya.naming_conventions.naming_convention import (
    NamingConvention)
from smks_core.maya.nodes.types.enums import MayaDgType, RigDagType
from smks_core.maya.nodes.shapes.constants import (SHAPE_TYPES,
                                                   DEFAULT_LINE_WIDTH)
from smks_core.maya.nodes.shapes.create.pymel import create_surface_shape
from smks_core.maya.nodes.shapes.enums import MayaShape
from smks_core.maya.nodes.shapes.get.pymel import get_atomic_components
from smks_core.maya.nodes.shapes.nurbs import set_shape_line_width
from smks_core.maya.nodes.shapes.presets.constants import (
    AXIS_TO_ROTATION_DICT, DEFAULT_ORIENTATION)
from smks_core.maya.nodes.shapes.presets.controller import (
    ShapePresetController)
from smks_core.maya.nodes.shapes.presets.enums import ShapePreset
from smks_core.maya.nodes.xforms.cmds import TRANSFORM_TYPES
from smks_core.maya.nodes.xforms.constants import (MAYA_IDENTITY,
                                                   DEFAULT_SCALE,
                                                   PM_TRANSFORM_TYPES)
from smks_core.maya.nodes.xforms.enums import MayaXform
from smks_core.maya.pymel.virtual_instances.get import get_pymel_item
from smks_core.maya.rigging.constants import (DEFAULT_AIM_AXIS,
                                              DEFAULT_CONTROLLER,
                                              DEFAULT_TRANSFORM_TYPE)
from smks_core.maya.rigging.create.config import DefaultNames
from smks_core.python.object_types import check_type


def dag_node(name: str='new_item#', parent: Transform=None,
             shape_type: MayaShape=None,
             matrix: List[float]=MAYA_IDENTITY,
             scale=DEFAULT_SCALE,
             shape_direction: Tuple[float, float, float]=DEFAULT_AIM_AXIS,
             shape_preset: ShapePreset=DEFAULT_CONTROLLER,
             transform_type: MayaXform=DEFAULT_TRANSFORM_TYPE,
             line_width: float=-1) -> DagNode:
    # Check inputs ############################################################

    LOGGER.info(f'name: {name}')
    LOGGER.info(f'parent: {parent}')
    LOGGER.info(f'shape_type: {shape_type}')
    LOGGER.info(f'matrix: {matrix}')
    LOGGER.info(f'scale: {scale}')
    LOGGER.info(f'shape_direction: {shape_direction}')
    LOGGER.info(f'shape_preset: {shape_preset}')
    LOGGER.info(f'transform_type: {transform_type}')
    LOGGER.info(f'line_width: {line_width}')

    if not transform_type and not parent:
        raise TransformError(f"Expected either a transform_type or a parent, "
                             f"got: {transform_type}, {parent}.")

    if transform_type and transform_type not in MayaXform:
        raise TypeError(f"Expected a transform of type {MayaXform}, "
                        f"got: {transform_type}.")

    if shape_type and shape_type not in MayaShape:
        raise TypeError(f"Expected a shape of type {MayaShape}, got: "
                        f"{shape_type}.")

    # Create transform ####################################################
    if transform_type:
        transform = _create_transform(transform_type, name=name, parent=parent)
        LOGGER.info(f'transform: {transform}')
        LOGGER.info(f'pm.objectType(transform): '
                    f'{pm.objectType(transform)}')
        assert pm.objectType(transform) == MayaXform.value
        if matrix:
            length = len(matrix)
            if length != 16:
                raise ValueError(f'matrix had invalid size {length}')
            pm.xform(transform, ws=True, matrix=matrix)
    elif parent:
        transform = get_pymel_item(parent)
        if not isinstance(transform, PM_TRANSFORM_TYPES):
            raise TypeError(f'Expected a ref_transform of type '
                            f'{TRANSFORM_TYPES}, got {transform.type()})')
    else:
        raise RuntimeError('Unable to define transform')

    # Create Shapes #######################################################
    shapes = []
    if shape_type and transform:
        shapes.append(create_shape(shape_type,
                                   transform=transform,
                                   shape_preset=shape_preset,
                                   shape_direction=shape_direction,
                                   scale=scale,
                                   name=transform,
                                   line_width=line_width))
    return transform


def create_controller(
        core_name=DefaultNames.CONTROLLER,
        matrix=MAYA_IDENTITY,
        naming_convention=DEFAULT_NAMING_CONVENTION,
        parent=None,
        side=None,
        extra_part: str=None,
        scale: Union[Tuple[float, float, float], List[float]]=DEFAULT_SCALE,
        shape_direction=DEFAULT_AIM_AXIS,
        shape_preset=DEFAULT_CONTROLLER,
        line_width: float=-1,
        transform_type: MayaXform=DEFAULT_TRANSFORM_TYPE):
    """
    Return a new controller item
    """
    _rig_element = RigDagType.CONTROLLER
    shape_type = _rig_element.value.shape_type
    name = naming_convention.get_name(core_name=core_name,
                                      item_type=_rig_element, side=side,
                                      extra_part=extra_part)
    if transform_type:
        check_type(transform_type, MayaXform, 'transform_type')
    else:
        transform_type =_rig_element.value.xform_type

    new_controller = dag_node(name=name, parent=parent,
                              shape_type=shape_type, matrix=matrix,
                              scale=scale, shape_direction=shape_direction,
                              shape_preset=shape_preset,
                              transform_type=transform_type,
                              line_width=line_width)
    return new_controller


def create_sys_controller(
        core_name='new_sys_controller#',
        matrix=MAYA_IDENTITY,
        naming_convention: NamingConvention=DEFAULT_NAMING_CONVENTION,
        parent=None,
        side=None,
        extra_part: str=None,
        scale=DEFAULT_SCALE,
        shape_direction=DEFAULT_AIM_AXIS,
        shape_preset: ShapePreset=DEFAULT_CONTROLLER,
        line_width:float=-1,
        transform_type=DEFAULT_TRANSFORM_TYPE):
    """
    Return a new controller item
    """
    if naming_convention is None:
        naming_convention = DEFAULT_NAMING_CONVENTION

    _rig_element = RigDagType.SYS_CONTROLLER
    name = naming_convention.get_name(core_name=core_name,
                                      item_type=_rig_element, side=side,
                                      extra_part=extra_part)
    shape_type = _rig_element.value.shape_type
    transform_type = transform_type if transform_type else (
        _rig_element.value.xform_type)
    new_controller = dag_node(name=name, parent=parent,
                              shape_type=shape_type,
                              matrix=matrix,
                              scale=scale,
                              shape_direction=shape_direction,
                              shape_preset=shape_preset,
                              transform_type=transform_type,
                              line_width=line_width)
    return new_controller


def create_preset_curve(core_name='new_preset_curve#',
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
    _rig_element = RigDagType.NURBS_CURVE
    name = naming_convention.get_name(core_name=core_name,
                                      item_type=_rig_element, side=side,
                                      extra_part=extra_part)
    transform_type = transform_type if transform_type else MayaXform.TRANSFORM
    return dag_node(name=name, parent=parent, shape_type=_rig_element,
                    matrix=matrix, scale=scale,
                    shape_direction=shape_direction,
                    shape_preset=shape_preset, transform_type=transform_type)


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
            core_name = _get_core_name_for_i_in_list(i, core_names)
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
                core_name = _get_core_name_for_i_in_list(i, core_names)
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
                            naming_convention=naming_convention, parent=parent,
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


def create_shape(shape_type: MayaShape,
                 transform: Transform,
                 shape_preset: ShapePreset=DEFAULT_CONTROLLER,
                 shape_direction=DEFAULT_AIM_AXIS,
                 scale=DEFAULT_SCALE,
                 name='new_shape#',
                 line_width: float=DEFAULT_LINE_WIDTH) -> List[Shape]:

    if shape_type not in SHAPE_TYPES:
        raise TypeError(f'Expected a shape_type {SHAPE_TYPES}, got: '
                        f'{shape_type}.')
    new_shapes = []

    shape_name = f'{name}Shape'
    # Get shape Amount (from shape_preset if nurbsCurve shape type si required)
    if 'nurbs' in shape_type and not shape_preset:
        raise ValueError(f"A shape preset is mandatory with '{shape_type}' "
                             f"shape type.")
    if shape_type == MayaDgType.NURBS_CURVE:
        shape_preset_controller = ShapePresetController()
        shape_dicts = shape_preset_controller.get_shape_dicts(shape_preset)
        if not shape_dicts:
            raise NameError(f'No shape_dict were found from shape_preset name:'
                            f' {shape_preset}')
        transform_name = f'{transform}'
        for i, shape_dict in enumerate(shape_dicts):
            shapes = create_curve_shape(shape_dict=shape_dict,
                                        transform=transform_name,
                                        shape_direction=shape_direction,
                                        scale=scale,
                                        line_width=line_width,
                                        name=f'{name}_{i + 1}')
            pymel_shapes = map(pm.PyNode, shapes)
            new_shapes.extend(pymel_shapes)

    else:
        new_shape = pm.createNode(shape_type, p=transform, name=shape_name)
        new_shapes.append(new_shape)

    if shape_type == MayaDgType.NURBS_SURFACE:
        create_surface_shape(shape=new_shape, shape_preset=shape_preset,
                             scale=scale)
    return new_shapes


def _delete_tmp_transform(tmp_transform_name: str):
    cmds.select(clear=True)
    pm.delete(tmp_transform_name)


def _get_shapes_from_transform(transform: str) -> List[str]:
    return cmds.listRelatives(transform, c=True, shapes=True)


def _parent_shapes_to_transform(shapes: List[str], transform: str):
    cmds.select(clear=True)
    cmds.parent(shapes, transform, relative=True, s=True)


def create_curve_shape(shape_dict: dict, transform: str,
                       shape_direction=DEFAULT_AIM_AXIS,
                       scale=DEFAULT_SCALE,
                       name='new_curve_shape#',
                       line_width: float=DEFAULT_LINE_WIDTH):
    """
    Create a curve shape
    Args:
        shape_dict:
        transform:
        shape_direction:
        scale:
        name:
        line_width:

    Returns:

    """
    _line_width = shape_dict.pop('lineWidth', None)  # remove lindWidth data
    override_color = shape_dict.pop('overrideColor', None)

    transform_name = f'{name}_tmp'
    tmp_transform = cmds.curve(name=transform_name, **shape_dict)
    tmp_transform_name = f'{tmp_transform}'
    set_lib_curve_direction(tmp_transform, shape_direction)

    scale_shapes(tmp_transform, scale)
    tmp_shapes = _get_shapes_from_transform(tmp_transform_name)

    _parent_shapes_to_transform(tmp_shapes, transform)
    _delete_tmp_transform(tmp_transform_name)

    shapes = _get_shapes_from_transform(transform)

    shape_name = f'{name}Shape'

    for s, shape in enumerate(shapes):
        if override_color:
            set_color(shape, override_color)

        if line_width is not None:
            cmds.setAttr(f'{shape}.lineWidth', line_width)
        cmds.rename(shape, shape_name)

    return _get_shapes_from_transform(transform)  # return renamed shapes.


def create_axes_locator_shape(
        transform: Transform,
        scale: Tuple[int, int, int]=DEFAULT_SCALE) -> List[Locator]:
    """
    Create and parent a triple coloured locator shape to given transform
    Args:
        transform: transform that will be the parent of the new shapes.
        scale: scale value

    Returns:
        new shapes
    """
    color_dict = {'x': 'red', 'y': 'green', 'z': 'blue'}
    new_shapes = []
    for axis in 'xyz':
        new_axis_shapes = create_shape(shape_type=MayaDgType.LOCATOR,
                                       transform=transform, scale=scale,
                                       name=f'{transform.shortName()}_{axis}')
        if len(new_axis_shapes) > 1:
            raise IndexError(f'Expected only one new_axis_shape, got '
                             f'{len(new_axis_shapes)}.')
        new_shape = new_axis_shapes[0]
        new_shape.localScale.set(0, 0, 0)
        cmds.setAttr(f'{new_shape}.localScale{axis.upper()}', 1)
        name_shape_name = f'{new_shape}'
        set_color(name_shape_name, color_dict.get(axis))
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

    line_width = cmds.getAttr(f'{item}.lineWidth')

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

    pm.delete(new_curve_transform)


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


def _get_core_name_for_i_in_list(i: int, core_names: list):
    """
    Returns a core name based on the index and list of core names.

    Parameters:
    i (int): Index for the core name.
    core_names (list of str): List of core names.

    Returns:
    str or None: Core name or None if the list is empty.

    - If core_names is empty, returns None.
    - If core_names has one item, appends i to it.
    - Otherwise, returns the core name at index i.

    Logs the core name using LOGGER.
    """
    LOGGER.info(f'Getting core_name from i: {i} and core_names: {core_names}')
    if not core_names:
        core_name = None
    elif len(core_names) == 1:
        core_name = f'{core_names[0]}{i}'
    else:
        core_name = core_names[i]
    LOGGER.info(f'{get_(1)}returning core_name: {core_name}')
    return core_name


def set_lib_curve_direction(transform, direction):
    """Set lib curve direction."""
    LOGGER.debug(f'direction: {direction}')
    rotation_dict = AXIS_TO_ROTATION_DICT
    LOGGER.debug(f'rotation_dict: {rotation_dict}')
    rotation = AXIS_TO_ROTATION_DICT.get(tuple(direction), DEFAULT_ORIENTATION)
    LOGGER.debug(f'Rotating shapes of rotation value: {rotation} ...')
    rotate_shapes(item=transform, rotation=rotation)


def rotate_shapes(item, rotation=(0, 0, 0)):
    """Rotate Shapes."""
    components = get_atomic_components([item])
    pm.xform(components, rotation=rotation)


def scale_shapes(item, scale=(1, 1, 1)):
    """Scale Shapes."""
    if not pm.objExists(item):
        raise RuntimeError(f"Given item {item} doesn't exist")
    components = get_atomic_components([item])
    pm.select(clear=True)
    sx, sy, sz = scale
    pm.scale(components, scale)


def delete_items_shapes(items):
    for item in items:
        delete_item_shapes(item)


def delete_item_shapes(item):
    if isinstance(item, (list, tuple)):
        raise TypeError(f'Expected a single item, got {type(item)}')
    shapes = item.getShapes()
    LOGGER.info(f'Deleting {len(shapes)} shapes...')
    pm.delete(shapes)


def _create_transform(transform_type: MayaXform,
                      name: str=DefaultNames.TRANSFORM,
                      parent: Transform=None):
    """Create a transform node with the given transform type and name. If
    both new_transform and parent are joints, automatically connect parent's
    scale into new_transform's inverseScale attribute."""
    new_transform = pm.createNode(transform_type.value, name=name,
                                  parent=parent)
    if all([isinstance(_, pm.nt.Joint) for _ in (new_transform, parent)]):
        try:
            pm.connectAttr(parent.scale, new_transform.inverseScale)
        except Exception as e:
            LOGGER.warning(str(e))
    return new_transform
