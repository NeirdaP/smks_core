# Pymel
import pymel.core as pm
from maya import cmds
from pymel.core.nodetypes import Transform

# Core - Utils
from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.smks_utils.maths import Vector3, DEFAULT_MIRROR_PLANE, AXES
from smks_core.src.smks_utils.python import check_type

# Core - Maya
from smks_core.src.maya.decorators import undoable
from smks_core.src.maya.core.nodes.dag.shapes.enums import MayaShapeType
from smks_core.src.maya.core.nodes.dag.shapes.nurbs_curves.presets import (
    ShapePreset)
from smks_core.src.maya.core.nodes.dag.constants import TYPED_TRANSFORMS_TYPES
from smks_core.src.maya.core.nodes.dag.transforms.enums import MayaXform
from smks_core.src.maya.naming_conventions.constants import (
    DEFAULT_NAMING_CONVENTION)
from smks_core.src.maya.rigging.smart_create import Mode
from smks_core.src.maya.rigging.constants import (DEFAULT_TRANSFORM_TYPE)
from ...maya.core.defaults import (DEFAULT_SHAPE_TYPE, DEFAULT_SHAPE_PRESET,
                                   DEFAULT_CONTROLLER, DEFAULT_AIM_AXIS,
                                   DEFAULT_UP_AXIS)
from smks_core.src.maya.core.nodes.dag.utils import get_lookat_matrix

# Core - Pymel
from smks_core.src.pymel.core.nodes.dag.dag_node_utils import dag_node
from .build_pymel_dag_node import BuiltPymelDagNode

# Local Imports
from .nodes.dag.shapes.utils import get_atomic_components
from .nodes.dag.xforms.utils import (get_pivots_center, get_pivots_size,
                                     mirror_joint)

from .nodes.dag.utils import get_matrices_and_ref_transforms
from ...maya.core.nodes.dag.transforms.joint_utils import \
    set_joint_orient_attribute_display_state
from ...smks_utils.maths.enums import Axes3D


@undoable
def create_placed_clones(suffix: str='_old_loc', constraint: bool=False):
    """
    Create a placed locator on each item from the selection
        Inspired from cometScripts
    Args:
        suffix:
        constraint:

    Returns:

    """
    selected_items = pm.ls(sl=True, long=True)
    for item in selected_items:
        short_name = item.split('|')[-1]
        new_locator = pm.spaceLocator(name=short_name + suffix)[0]
        if constraint:
            p_const = pm.parentConstraint(item, new_locator, mo=False)
            pm.select(clear=True)
            pm.delete(p_const)
        else:
            matrix = pm.xform(item, q=True, ws=True, matrix=True)
            pm.xform(new_locator, ws=True, matrix=matrix)
    pm.select(selected_items, replace=True)


def create_item_at_center(center=(0, 0, 0),
                          aim_target_position=(),
                          up_target_position=(),
                          aim_axis=DEFAULT_AIM_AXIS,
                          up_axis=DEFAULT_UP_AXIS,
                          transform_type=DEFAULT_TRANSFORM_TYPE,
                          shape_type=MayaShapeType.LOCATOR,
                          shape_preset=DEFAULT_CONTROLLER,
                          name='centered_item#') -> BuiltPymelDagNode:
    """
    Args:
        center:
        aim_target_position:
        up_target_position:
        aim_axis:
        up_axis:
        transform_type:
        shape_type:
        shape_preset:
        name:

    Returns:

    """
    check_type(transform_type, MayaXform, 'transform_type')
    matrix = get_lookat_matrix(center,
                               aim_target_position,
                               up_target_position,
                               aim_axis=aim_axis,
                               up_axis=up_axis)
    new_node = dag_node(transform_type=transform_type,
                        shape_type=shape_type, shape_preset=shape_preset,
                        matrix=matrix, name=name)

    if transform_type is MayaXform.JOINT:
        set_joint_orient_attribute_display_state(new_node.transform_name,
                                                 keyable=True)

    # item = pm.rename(transform, name)  # Useless?
    pm.xform(new_node.transform, ws=True, translation=center)
    # if aim and up:
    #     LOGGER.warning('Aim and Up Functionality not yet implemented')
    return new_node


@undoable
def create_placed_item(items, transform_type=DEFAULT_TRANSFORM_TYPE,
                       shape_type=MayaShapeType.LOCATOR,
                       shape_preset=DEFAULT_SHAPE_PRESET,
                       aim_target_position=(),
                       up_target_position=(), local_axis:bool=True,
                       name='placed_item#',
                       naming_convention=DEFAULT_NAMING_CONVENTION,
                       item_type=DEFAULT_TRANSFORM_TYPE,
                       # suffix='',
                       ) -> BuiltPymelDagNode:
    """

    Args:
        items:
        transform_type:
        shape_type:
        shape_preset:
        aim_target_position:
        up_target_position:
        local_axis:
        name:
        naming_convention:
        item_type:

    Returns:

    """
    assert items, f'Expected items, got: {items}'

    # Convert Items into atomic_components
    atomic_components = get_atomic_components(items)
    if not atomic_components:
        raise RuntimeError(f'No atomic components could be found from items '
                           f'{items}')

    # Get Center from atomic_components
    center = get_pivots_center(atomic_components)

    item_name = naming_convention.compute_name(name, item_type)

    # Create Placed Item
    placed_item = create_item_at_center(center=center,
                                        transform_type=transform_type,
                                        shape_type=shape_type,
                                        shape_preset=shape_preset,
                                        aim_target_position=aim_target_position,
                                        up_target_position=up_target_position,
                                        name=item_name)

    if transform_type is MayaXform.JOINT:
        # Set radius joint's from given item's bouding box
        # str_atomic_components = [str(_) for _ in atomic_components]
        # bbox = cmds.xform(
        #     str_atomic_components, q=True, ws=True, boundingBox=True)
        bbox = pm.exactWorldBoundingBox(atomic_components)
        size = []
        for i in range(3):
            size.append(bbox[i + 3] - bbox[i])
        # maya.cmds.setAttr('{}.radius'.format(placed_item), max(size))
        placed_item.transform.radius.set(max(size))
    # if suffix:
    #     placed_item = pm.rename(
    #         placed_item, '_'.join((placed_item, suffix)))

    # maya.cmds.setAttr("{}.displayLocalAxis".format(placed_item), local_axis)
    placed_item.transform.displayLocalAxis.set(local_axis)

    return placed_item


@undoable
def create_placed_items(items: list,
                        transform_type: MayaXform=DEFAULT_TRANSFORM_TYPE,
                        shape_type: MayaShapeType=DEFAULT_SHAPE_TYPE,
                        shape_preset: ShapePreset=DEFAULT_SHAPE_PRESET,
                        ups: list=None,
                        orient: bool=True,
                        auto_parent: bool=True,
                        local_axis=True,
                        name: str=None,
                        aim_axis: Vector3=DEFAULT_AIM_AXIS,
                        up_axis: Vector3=DEFAULT_UP_AXIS,
                        mirror_plane: Vector3=DEFAULT_MIRROR_PLANE,
                        min_size: float=0.001,
                        naming_convention=DEFAULT_NAMING_CONVENTION,
                        item_type=DEFAULT_TRANSFORM_TYPE):
    """
    Args:
        items:
        transform_type:
        shape_type:
        shape_preset:
        ups:
        orient:
        auto_parent:
        local_axis:
        name:
        aim_axis:
        up_axis:
        mirror_plane:
        min_size:
        naming_convention:
        item_type:

    Returns:

    Raises:
        ValueError: If items is empty
    """
    check_type(items, (list, tuple), 'items')
    if not items:
        raise ValueError(f'Expected items, got: {items}')
    check_type(transform_type, MayaXform, 'transform_type')
    check_type(shape_preset, ShapePreset, 'shape_preset')
    if mirror_plane is not None:
        check_type(mirror_plane, Vector3, 'mirror_plane')


    placed_items = []
    center_positions = []
    up_positions = []
    radii = []
    default_base_name = 'placed_item#'
    renamed_placed_items = []

    for i, item in enumerate(items):
        LOGGER.info(f'item: {item}')
        constraint_config = {'aimVector': aim_axis, 'upVector': up_axis}
        center_components = get_atomic_components(item)
        center = get_pivots_center(center_components)

        size = get_pivots_size(center_components)
        if size <= min_size and len(center_components) > 1:
            LOGGER.error(f'center_components: {center_components}')
            raise ValueError(f'Expected a size > {min_size}, got: {size} ('
                             f'from {len(center_components)} components).')

        up_objects: list = []
        up_target_position = ''

        if ups:
            n = i - 1
            if n in range(len(ups)):
                up_components = get_atomic_components(ups[n])
                up_target_position = get_pivots_center(up_components)

                if orient:
                    result = create_placed_item(
                        items=up_components,
                        transform_type=transform_type,
                        shape_type=shape_type,
                        shape_preset=shape_preset,
                        up_target_position=(),
                        local_axis=True,
                        name=f'tmp_up_{n}_loc',
                        naming_convention=naming_convention,
                        item_type=item_type,
                    )
                    up_object = result.transform
                    LOGGER.info(f'Orienting up_object: {up_object}')

                    constraint_config['worldUpType'] = "object"
                    constraint_config['worldUpObject'] = up_object
                    up_objects.append(up_object)
                else:
                    constraint_config['worldUpType'] = "vector"
                    constraint_config['worldUpVector'] = up_target_position

        if not name:
            name = str(default_base_name)

        pm.select(clear=True)
        result = create_placed_item(items=item,
                                         transform_type=transform_type,
                                         shape_type=shape_type,
                                         shape_preset=shape_preset,
                                         aim_target_position=(),
                                         up_target_position=up_target_position,
                                         local_axis=local_axis,
                                         name=f'{name}_{i + 1}',
                                         naming_convention=naming_convention,
                                         item_type=item_type)
        placed_item = result.transform
        radius = size if size else min_size
        radii.append(radius)
        if i:
            if orient:
                constraint = pm.aimConstraint(placed_item, placed_items[-1],
                                              **constraint_config)
                pm.delete(constraint)
            if up_objects:
                pm.delete(up_objects)
            if auto_parent:
                pm.parent(placed_item, placed_items[-1])

        center_positions.append(center)
        up_positions.append(up_target_position)
        placed_items.append(placed_item)

    LOGGER.info(f'transform_type: {transform_type}')
    if transform_type is MayaXform.JOINT:
        pm.makeIdentity(placed_items[0], apply=True)
        placed_items[-1].jo.set(0, 0, 0)

        # Resize joints radius
        for i, item in enumerate(placed_items):
            radius = 1.0
            if radii:
                radius = radii[-1]
            if i in range(len(radii)):
                radius = radii[i]
            item.radius.set(radius)
    else:
        placed_items[-1].r.set(0, 0, 0)

    LOGGER.info(f'mirror_plane: {mirror_plane}')
    if mirror_plane:
        # Get items_to_mirror list
        items_to_mirror = []
        if auto_parent:
            # Only mirror the root item
            items_to_mirror.append(placed_items[0])
        else:
            # Mirror every item created
            items_to_mirror = list(placed_items)

        # Mirror items_to_mirror
        if items_to_mirror:
            placed_items.extend(mirror_joint(items_to_mirror,
                                             mirror_plane=mirror_plane))
    return placed_items


def create_replace_locators(source_items):
    """

    :param source_items:
    :type source_items:
    :return:
    :rtype:
    """
    for item in source_items:
        if not pm.objExists(item):
            continue
        for step in ['new', 'old']:
            pm.select(item, replace=True)
            create_placed_clones(suffix=f'_{step}_loc', constraint=True)


def smart_create_items(transform_type: MayaXform=DEFAULT_TRANSFORM_TYPE,
                       shape_type: MayaShapeType=None,
                       shape_preset: ShapePreset=DEFAULT_CONTROLLER,
                       shape_direction: Vector3=DEFAULT_AIM_AXIS,
                       ref_transforms: list = None,
                       selected_items: list = None,
                       mode=Mode.IGNORE_SELECTION_MATRICES):

    LOGGER.info(f'mode: {mode}')
    LOGGER.info(f'ref_transforms: {ref_transforms}')

    mode_data = get_matrices_and_ref_transforms(transform_type=transform_type,
                                                shape_type=shape_type,
                                                ref_transforms=ref_transforms,
                                                selected_items=selected_items,
                                                mode=mode)
    LOGGER.info(f'mode_data: {mode_data}')


    # Get Matrices
    matrices = mode_data.get('matrices')
    if matrices:
        ref_transforms = []

    # create.create_multi(
    #     transform_type=transform_type,
    #     shape_type=shape_type,
    #     shape_preset=shape_preset,
    #     shape_direction=shape_direction,
    #     ref_transforms=mode_data.get('ref_transforms'),
    #     matrices=matrices)
    # create.create_items(
    #     transform_type=transform_type,
    #     shape_type=shape_type,
    #     shape_preset=shape_preset,
    #     shape_direction=shape_direction,
    #     ref_transforms=mode_data.get('ref_transforms'),
    #     matrices=matrices)

    if ref_transforms and matrices:
        raise ValueError('Please only use ref_transforms or matrices '
                         'separately')
    elif ref_transforms and not matrices:
        return ref_transforms
    elif transform_type and matrices:
        transforms = []
        for matrix in matrices:
            transforms.append(dag_node(shape_type=shape_type,
                                       matrix=matrix,
                                       shape_direction=shape_direction,
                                       shape_preset=shape_preset,
                                       transform_type=transform_type))
        return transforms
    else:
        raise ValueError('Unrecognized configuration.')
