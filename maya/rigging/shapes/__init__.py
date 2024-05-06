import pymel.core as pm
from smks_core.logging import LOGGER, SPACE
from smks_core.maya.decorators import undoable
from smks_core.maya.rigging.create_multi import preset_curves
from smks_core.maya.shapes import delete_items_shapes
from smks_core.maya.naming_conventions import DEFAULT_NAMING_CONVENTION
from smks_core.maya.xforms import DEFAULT_SCALE
from smks_core.maya.rigging.config import DEFAULT_AIM_AXIS, DEFAULT_CONTROLLER


@undoable
def update_with_nurbs(items, replace=False,
                      naming_convention=DEFAULT_NAMING_CONVENTION,
                      scale=DEFAULT_SCALE, shape_direction=DEFAULT_AIM_AXIS,
                      shape_preset=DEFAULT_CONTROLLER):
    if not isinstance(items, (list, tuple)):
        raise TypeError('Expected an items argument of type {}, got {}'.format(
            (list, tuple), type(items)))
    if replace:
        delete_items_shapes(items)
    new_curve_transforms = preset_curves(core_names=[], matrices=[],
                                         naming_convention=naming_convention,
                                         parents=items, side=None, scale=scale,
                                         shape_direction=shape_direction,
                                         shape_preset=shape_preset,
                                         transform_type=None)
    for item, new_curve_transform in zip(items, new_curve_transforms):
        shapes = new_curve_transform.getShapes()
        pm.parent(shapes, item, s=True, r=True)
        for i, shape in enumerate(shapes):
            pm.rename(shape, f'{item.nodeName()}{i + 1}Shape')

        remaining_shapes = new_curve_transform.getShapes()
        relatives = new_curve_transform.listRelatives(ad=True)
        assert not remaining_shapes, (
            f'temporary transform new_curve_transform {new_curve_transform} '
            f'still has remaining shapes: {remaining_shapes}.')
        assert not relatives, (f'temporary transform new_curve_transform '
                               f'{new_curve_transform} has unexpected '
                               f'relatives: {relatives}.')
        pm.delete(new_curve_transform)

    LOGGER.debug(f'{SPACE}updated {len(items)} items.')
    LOGGER.debug(f'{SPACE}results: {items}')
    return items
