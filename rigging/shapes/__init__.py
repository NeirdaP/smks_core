import pymel.core as pm
from smks_core.logging import LOGGER, SPACE
from smks_core.rigging import create_multi
from smks_core.utils.maya import decorators
from smks_core.utils.maya import shapes
from smks_core.naming_conventions import DEFAULT_NAMING_CONVENTION
from smks_core.utils.maya.xforms import DEFAULT_SCALE
from smks_core.rigging import DEFAULT_CONTROLLER, DEFAULT_AIM_AXIS


@decorators.undoable
def update_with_nurbs(
        items, replace=False,
        naming_convention=DEFAULT_NAMING_CONVENTION,
        scale=DEFAULT_SCALE,
        shape_direction=DEFAULT_AIM_AXIS,
        shape_preset=DEFAULT_CONTROLLER):
    if not isinstance(items, (list, tuple)):
        raise TypeError('Expected an items argument of type {}, got {}'.format(
            (list, tuple), type(items)))
    if replace:
        shapes.delete_items_shapes(items)
    new_curve_transforms = create_multi.preset_curves(
        core_names=[],
        matrices=[],
        naming_convention=naming_convention,
        parents=items,
        side=None,
        scale=scale,
        shape_direction=shape_direction,
        shape_preset=shape_preset,
        transform_type=None
    )
    for item, new_curve_transform in zip(items, new_curve_transforms):
        pm.parent(new_curve_transform.getShapes(), item, s=True, r=True)

    LOGGER.debug('{}updated {} items.'.format(SPACE, len(items)))
    LOGGER.debug('{}results: {}'.format(SPACE, items))
    return items
