# Standard Libraries
from typing import Any

# Pymel
from pymel import core as pm
from pymel.core import MeshVertex, MeshEdge, MeshFace
from pymel.core.nodetypes import Transform, Joint

# Core - Utils

# Core - Maya
from smks_core.src.maya.core.decorators import undoable
from smks_core.src.maya.core.nodes.dag.shapes.enums import MayaShapeType
from smks_core.src.maya.core.nodes.dag.constants import TRANSFORM_TYPES
from smks_core.src.maya.core.nodes.dag.transforms.enums import MayaXform
from smks_core.src.maya.rigging.constants import DEFAULT_TRANSFORM_TYPE
from smks_core.src.maya.rigging.smart_create import Mode, DEFAULT_MATRICES

# Pymel

# Local Relative Imports
from .constants import MODE_TO_MATRICES_FUNCTION
from .shapes.utils import get_atomic_components
from .xforms.utils import get_pivots_center


def get_related_transform(item: Any) -> Transform:
    """
    Args:
        item:
    Returns:
        item if it is a transform node, or the transform related to
        item (assuming it is a component).
    """
    if isinstance(item, Transform):
        return item
    elif isinstance(item, (MeshVertex, MeshEdge, MeshFace)):
        return item.node().getTransform()


def get_related_transforms(items: list[Any]) -> list[Transform]:
    return list({get_related_transform(_) for _ in items})


def get_matrices_from_mode(mode: Mode, selected_items):
    if mode in MODE_TO_MATRICES_FUNCTION:
        return MODE_TO_MATRICES_FUNCTION[mode](selected_items)
    else:
        raise RuntimeError(f"Unrecognized mode: {mode}")


@undoable
def snap_items(
        items_to_snap: list[Transform | Joint] | tuple[Transform | Joint],
        target_items: list[Transform | Joint] | tuple[Transform | Joint]):
    """snap given items"""

    if not target_items:
        raise ValueError(f"Expected target_items, got: {target_items=}")
    if not items_to_snap:
        raise ValueError(f"Expected items_to_snap, got: {items_to_snap=}")

    # Get target settings
    settings = {'ws': True}
    targets = []
    transform_item_types: list[str] = list(TRANSFORM_TYPES)
    transform_item_types.append('locator')
    object_type = pm.objectType(target_items[0])
    if len(target_items) == 1 and object_type in transform_item_types:
        settings['matrix'] = pm.xform(
            target_items, q=True, ws=True, matrix=True)
        targets = list(target_items)
    else:
        atomic_components = get_atomic_components(target_items)
        settings['translation'] = get_pivots_center(atomic_components)
        targets = list(atomic_components)

    # Snap items
    for item in items_to_snap:
        pm.xform(item, **settings)


def get_matrices_and_ref_transforms(
        transform_type: MayaXform=DEFAULT_TRANSFORM_TYPE,
        shape_type: MayaShapeType=None,
        selected_items: list=None,
        ref_transforms: list=None,
        mode: Mode=Mode.IGNORE_SELECTION_MATRICES):
    """
    Args:
        transform_type:
        shape_type:
        selected_items:
        ref_transforms:
        mode:

    Returns:

    """
    matrices = list(DEFAULT_MATRICES)

    if selected_items and mode:
        if mode is Mode.IGNORE_SELECTION_MATRICES:
            ref_transforms = []
        elif mode is Mode.CREATE_AT_CENTER_MATRICES and not transform_type:
            ref_transforms = []
        matrices = get_matrices_from_mode(mode, selected_items)

    if not transform_type and not shape_type:
        raise RuntimeError("Please specify at least a transform or a shape "
                           "type")

    if all([not transform_type, not ref_transforms]) and shape_type:
        raise RuntimeError("Please specify a transform type or select "
                           "transforms to create new shapes on")
    return {'matrices': matrices, 'ref_transforms': ref_transforms}


def get_main_axis_old(item, tolerance=0.001):
    """Get Main Axis (Deprecated)."""
    main_axis = None
    translates = pm.xform(item, query=True, t=True)

    main_axis = [0, 0, 0]
    for i in range(len(main_axis)):
        if abs(translates[i]) > tolerance:
            main_axis[i] = translates[i] / abs(translates[i])
    return main_axis
