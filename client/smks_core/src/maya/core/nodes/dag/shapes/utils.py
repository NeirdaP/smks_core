from __future__ import annotations

# Maya
from maya import cmds
import maya.api.OpenMaya as om

from smks_core.src.exceptions import TooManyShapesError
# Core - Utils
from smks_core.src.smks_utils.logging import LOGGER, print_list
from smks_core.src.smks_utils.maths import AXES

# Core - Maya
from smks_core.src.maya.core.decorators import undoable

# Local Relative Imports
from .constants import DEFORMABLE_TYPES
from .enums import MayaShapeType


def display_shape(item: str, state=False) -> bool:
    """

    Args:
        item: item name
        state: visibility state of the shape you want to apply.

    Returns:
        True if done

    Raises:
        ValueError: if provided item is empty
    """
    if not item:
        raise ValueError(f'Expected an item, got: {item}.')
    shapes = cmds.listRelatives(item, shapes=True)
    for shape in shapes:
        cmds.setAttr(f'{shape}.visibility', state)
    return True


def display_shapes(items, state=False):
    if not items:
        raise ValueError('Expected a list with at least one item, got: '
                         f'{items}.')
    for item in items:
        display_shape(item=item, state=state)
    return True


def delete_shapes_from_transforms(items):
    for item in items:
        delete_shapes_from_transform(item)


def delete_shapes_from_transform(transform: str):
    if isinstance(transform, (list, tuple)):
        raise TypeError(f'Expected a single item, got {type(transform)}')
    shapes = get_transform_shapes(transform)
    if not shapes:
        return

    LOGGER.info(f'Deleting {len(shapes)} shapes...')
    cmds.delete(shapes)


def get_shape_scale(size, ref_size, scale):
    ratio = float(size) / float(ref_size)
    scale = [s * ratio for s in scale]
    return scale


def get_deformable_items() -> list[str]:
    """Get a list of transforms that have a deformable shape."""
    deformable_items = []
    items = cmds.ls(type=DEFORMABLE_TYPES, long=True) or []
    for item in items:
        transforms = cmds.listRelatives(item, parent=True, fullPath=True) or []
        if len(transforms) != 1:
            raise IndexError('Unexpected amount of transforms')
        transform = transforms[0]
        if transform not in deformable_items:
            deformable_items.append(transform)
    return deformable_items


def is_intermediate(shape: str) -> bool:
    return cmds.getAttr(f"{shape}.intermediateObject")


def normalize_shape_type(shape_type: str | MayaShapeType) -> str:
    if isinstance(shape_type, str):
        return shape_type
    elif isinstance(shape_type, MayaShapeType):
        return shape_type.value
    raise TypeError(f"Unsupported {shape_type=}.")


def get_shapes(transform: str,
               shape_type: str | MayaShapeType = None) -> list[str]:
    """

    Args:
        transform:
        shape_type:

    Returns:
        List of shapes.
    """
    kwargs = dict(c=True, s=True, fullPath=True)
    if shape_type is not None:
        kwargs["type"] = normalize_shape_type(shape_type)
    return cmds.listRelatives(transform, **kwargs)


def get_shape(transform: str, shape_type=None) -> str | None:
    """

    Args:
        transform:
        shape_type:

    Returns:
        List of shapes.
    """
    shapes = get_shapes(transform, shape_type=shape_type)
    amount = len(shapes)
    if not shapes:
        return None
    elif amount > 1:
        raise TooManyShapesError(f"Expected only one shape, got {amount}: "
                                 f"{shapes}", shapes)
    return shapes[0]


def get_ghost_shapes(item: str) -> list[str]:
    """Get Ghost Shapes."""
    assert not isinstance(item, (list, tuple))
    shapes = get_shapes(item)
    if cmds.objectType(item) in DEFORMABLE_TYPES:
        shapes = [item]

    ghost_shapes = []
    for shape in shapes:
        connections = cmds.listConnections(shape)
        intermediate = is_intermediate(shape)
        if connections:
            real_connections = []
            for connection in connections:
                if cmds.objectType(connection) != 'hyperLayout':
                    real_connections.append(connection)
            if not real_connections:
                if intermediate:
                    ghost_shapes.append(shape)
        else:
            if intermediate:
                ghost_shapes.append(shape)
    return ghost_shapes


def get_items_ghost_shapes(items: list[str] | None=None):
    """Get Items Ghost Shapes."""
    if not items:
        items = get_deformable_items()
        if not items:
            raise RuntimeError('No deformable item found from the scene')

    items_ghost_shapes = []
    for item in items:
        ghost_shapes = get_ghost_shapes(item)
        if ghost_shapes:
            items_ghost_shapes.extend(ghost_shapes)
    return items_ghost_shapes


def get_transform_shapes(transform: str):
    # check_maya_transform(transform)
    # return cmds.listRelatives(transform, shapes=True, fullPath=True) or []
    return cmds.listRelatives(transform, c=True, s=True, fullPath=True)


def match_shape(source_transform: str, destination_transform: str):
    """
    Make dest_transform's shape match source_transform's using
    outMesh -> inMesh temporary connection.
    Args:
        source_transform:
        destination_transform:

    Returns:

    """
    print(f"Matching {source_transform=} -> {destination_transform=}")
    source_shapes = get_transform_shapes(source_transform)
    dest_shapes = get_transform_shapes(destination_transform)
    if not len(source_shapes) == len(dest_shapes):
        raise ValueError(f"Expected same amount of shapes, got: "
                         f"{source_shapes=}, {dest_shapes=}")
    for source_shape, dest_shape in zip(source_shapes, dest_shapes):
        src_mesh = f"{source_shape}.outMesh"
        dest_mesh = f"{dest_shape}.inMesh"
        print(f"Connecting {src_mesh=} -> {dest_mesh=}")
        cmds.connectAttr(src_mesh, dest_mesh)
        cmds.refresh()
        cmds.disconnectAttr(src_mesh, dest_mesh)


def get_shape_color(shape) -> int:
    return cmds.getAttr(f'{shape}.overrideColor')


def get_deformables_from_items(items: list[str]) -> list[str]:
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


def get_line_width(node: str) -> float:
    """
    Args:
        node: transform or shape

    Returns:

    Raises:
        ValueError: if more than 1 value is returned.
    """
    try:
        output_value: float | list[float] = cmds.getAttr(f'{node}.lineWidth')
        if isinstance(output_value, (tuple, list)):
            if len(set(output_value)) > 1:
                raise ValueError('Different line_width values have been found '
                                 'from: {item}')
            return output_value[0]
        else:
            return output_value
    except ValueError as e:
        LOGGER.warning(f'Unable to get lineWidth from {node=}: {e}')
        return -1


def get_locator_scale_attributes(shape: str) -> list[str]:
    locator_scale_attributes = []
    for axis in AXES:
        scale_attribute = f'{shape}.localScale{axis.upper()}'
        if cmds.objExists(scale_attribute):
            if cmds.getAttr(scale_attribute) > 0:
                locator_scale_attributes.append(scale_attribute)
    return locator_scale_attributes


def mirror_nurbs_curve(source_shape, dest_shape):
    sel = om.MSelectionList()
    sel.add(source_shape)
    sel.add(dest_shape)
    source_dag = sel.getDagPath(0)
    dest_dag = sel.getDagPath(1)

    source_fn = om.MFnNurbsCurve(source_dag)
    dest_fn = om.MFnNurbsCurve(dest_dag)

    cmds.connectAttr(f'{source_shape}.worldSpace[0]', f'{dest_shape}.create', force=True)

    for i in range(source_fn.numCVs):
        pos = source_fn.cvPosition(i, om.MSpace.kWorld)
        mirror_pos = om.MPoint(-pos.x, pos.y, pos.z)
        dest_fn.setCVPosition(i, mirror_pos, om.MSpace.kWorld)

    dest_fn.updateCurve()
    cmds.refresh()
    cmds.disconnectAttr(f'{source_shape}.worldSpace[0]', f'{dest_shape}.create')


def set_smooth_level(shape, smooth_level):
    """Set smooth level."""
    smooth_level = min(smooth_level, 3)
    sub_shapes = cmds.ls(shape, sn=True) or []
    for sub_shape in sub_shapes:
        if cmds.objExists(sub_shape):
            cmds.setAttr(f'{sub_shape}.smoothLevel', smooth_level)


def optimize_smooth(items):
    """Optimize smooth."""
    if not items:
        return

    for item in items:
        if cmds.objectType(item) == "transform":
            shapes = cmds.listRelatives(item, children=True, shapes=True) or []
        else:
            shapes = [item]

        for shape in shapes:
            if cmds.objectType(shape) == "mesh":
                set_smooth_level(shape, 1)


def add_locator_shape(item):
    """Add a locator shape to the given item (should be a transform)."""
    locator = cmds.spaceLocator()[0]
    locator_shape = cmds.listRelatives(locator, shapes=True)[0]

    new_name = f'{item}_loc_shape'
    locator_shape = cmds.rename(locator_shape, new_name)
    cmds.parent(locator_shape, item, r=True, s=True)
    cmds.delete(locator)
    return True


@undoable
def add_locator_shape_to_items(items=None):
    """If no items are provided, then the current selection will be used."""
    if not items:
        items = cmds.ls(sl=True)

    for item in items:
        add_locator_shape(item)
    cmds.select(items, replace=True)
    return True
