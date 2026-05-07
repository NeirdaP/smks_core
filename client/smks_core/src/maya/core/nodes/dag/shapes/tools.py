from pymel import core as pm

from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.maya.core.decorators import undoable


def add_locator_shape(item):
    """Add a locator shape to the given item (should be a transform)."""
    previous_shapes = pm.listRelatives(item, shapes=True)
    locator = pm.spaceLocator()

    locator_shape = pm.listRelatives(locator, shapes=True)
    new_name = '{}_loc_shape'.format(item)
    locator_shape = pm.rename(locator_shape, new_name)
    pm.parent(locator_shape, item, r=True, s=True)

    # Delete locator transform
    pm.delete(locator)
    return True


@undoable
def add_locator_shape_to_items(items=None):
    """If no items are provided, then the current selection will be used."""
    if not items:
        items = pm.ls(sl=True)

    for item in items:
        add_locator_shape(item)
    pm.select(items, replace=True)
    return True


def set_smooth_level(shape, smooth_level):
    """Set smooth level."""
    sub_shapes = pm.ls(shape, sn=True)
    for sub_shape in sub_shapes:
        if pm.objExists(sub_shape):
            if smooth_level > 3:
                smooth_level = 3

            # cmds.setAttr('{}.smoothLevel'.format(sub_shape, smooth_level))
            sub_shape.smoothLevel.set(smooth_level)
            # cmds.setAttr(sub_shape+'.useSmoothPreviewForRender', 0)


def optimize_smooth(items):
    """Optimize smooth."""
    if items:
        for item in items:
            shapes = []
            if pm.objectType(item) == "transform":
                shapes = pm.listRelatives(item, c=True, s=True)
            else:
                shapes = items

            if shapes:
                for shape in shapes:
                    if pm.objectType(shape) == "mesh":
                        set_smooth_level(shape, 1)


def mirror_nurbs_curve(source_shape, dest_shape):
    LOGGER.info(f'Mirroring source_shape: {source_shape} -> dest_shape: '
                f'{dest_shape}...')
    source_points = pm.ls(f'{source_shape}.cv[*]', fl=True)
    dest_points = pm.ls(f'{dest_shape}.cv[*]', fl=True)

    pm.connectAttr(source_shape.worldSpace[0], dest_shape.create,
                   force=True)
    for source_cv, dest_cv in zip(source_points, dest_points):
        position = source_cv.getPosition(space="world")
        mirror_vector = [-1, 1, 1]
        mirror_position = [a * b for a, b in zip(position, mirror_vector)]
        dest_cv.setPosition(mirror_position, space="world")
    pm.refresh()
    pm.disconnectAttr(source_shape.worldSpace[0], dest_shape.create)
