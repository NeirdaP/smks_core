"""Update Item Shape."""
from smks_core.logging import LOGGER, SPACE
import pymel.core as pm

from smks_core.maya.decorators import undoable
from smks_core.maya.display import set_color_index
from smks_core.maya.naming import check_homonyms
from smks_core.maya.nodes import NodeType
from smks_core.maya.selection.pymel import get_selected_items
from smks_core.maya.selection.pymel import select_items
from smks_core.maya.shapes import (get_shape_atomic_components,
                                   scale_shapes, get_shapes, )
from smks_core.maya.rigging.constants import DEFAULT_SIZE
from smks_core.maya.xforms.pymel import get_pivots_size


def _get_shape_color(shape):
    color_index = pm.getAttr('{}.overrideColor'.format(shape))
    return color_index


def _set_shape_color(ref_shape, i, color_indexes):
    if i in range(len(color_indexes)):
        color_index = color_indexes[i]
    else:
        color_index = color_indexes[-1]
    set_color_index(ref_shape, color_index)


def _get_shape_scale(size, ref_size, scale):
    ratio = float(size) / float(ref_size)
    scale = [s * ratio for s in scale]
    return scale


def _set_shape_scale(ref_shape, scale, allow_rescale=True):
    if allow_rescale:
        scale_shapes(ref_shape, scale=scale)


def _set_shape_nice_name(ref_shape, item):
    transform = item.split('|')[-1]
    nice_name = f'{transform}Shape'
    ref_shape = pm.rename(ref_shape, f'{nice_name}#')
    return ref_shape


def _parent_shape(ref_shape, item):
    ref_shape = pm.parent(ref_shape, item, r=True, s=True)[0]
    return ref_shape


@undoable
def add_nurbs_shape_to_item(item, ref_shape_item, replace_shape=False,
                            scale=(1, 1, 1), smart_resize=True, line_width=None):
    """Add Shape To Item."""
    shapes = get_shapes(item)

    # Get previous color indexes and sizes --------------------------------
    color_indexes = []
    sizes = []
    if shapes:
        for shape in shapes:
            if not check_homonyms(shape):
                raise RuntimeError('shape is not valid. Please check script '
                                   'editor.')

            color_index = _get_shape_color(shape)
            if color_index not in color_indexes:
                color_indexes.append(color_index)

            if smart_resize:
                # Get shape size
                shape_components = get_shape_atomic_components(shape)
                sizes.append(get_pivots_size(shape_components))
        if replace_shape:
            pm.delete(shapes)

    if color_indexes:
        for _ in color_indexes:
            LOGGER.info('{}- {}'.format(SPACE * 2, _))
    else:
        LOGGER.info('No color_indexes could be found from shapes.')

    size = DEFAULT_SIZE
    if sizes:
        size = max(sizes)
    else:
        LOGGER.debug('No sizes could be found from shapes.')
    # ---------------------------------------------------------------------

    # store line width ---------------------------------------------------
    line_widths = [shape.lineWidth.get() for shape in
                   ref_shape_item.getShapes(type=NodeType.NURBS_CURVE)]

    # Create ref_shapes ---------------------------------------------------

    ref_duplicate = pm.duplicate(ref_shape_item, rr=True, rc=True)[0]
    ref_shapes = get_shapes(ref_duplicate)
    ref_sizes = []
    for shape in ref_shapes:
        shape_components = get_shape_atomic_components(shape)
        ref_sizes.append(get_pivots_size(shape_components))

    ref_size = max(ref_sizes)

    if ref_size and size > ref_size:
        scale = _get_shape_scale(size, ref_size, scale)

    # Parent ref_shapes ---------------------------------------------------
    for i, ref_shape in enumerate(ref_shapes):
        if scale != (1, 1, 1):
            _set_shape_scale(ref_shape, scale)

        line_width = line_widths[i]
        ref_shape = _parent_shape(ref_shape, item)
        ref_shape = _set_shape_nice_name(ref_shape, item)
        if line_width is not None:
            ref_shape.lineWidth.set(line_width)

        if color_indexes:
            _set_shape_color(ref_shape, i, color_indexes)

    pm.delete(ref_duplicate)


@undoable
def add_shape_to_items(items, ref_shape_item, replace_shape=False):
    """Add Shape To Items."""
    for item in items:
        add_nurbs_shape_to_item(item, ref_shape_item, replace_shape=replace_shape)
    pm.delete(ref_shape_item)


def update_items_shape(
        items, shape_ref_item, replace_shape=True, mirror_axis='None',
        scale=(1, 1, 1), line_width=-1):
    """Update Items Shape."""
    selected_items = get_selected_items()
    for item in items:
        shape_ref_duplicate = pm.duplicate(shape_ref_item, rr=True,
                                           rc=True)[0]
        if scale != (1, 1, 1):
            scale_shapes(shape_ref_duplicate, scale=scale)
        add_nurbs_shape_to_item(
            item, shape_ref_duplicate, replace_shape=replace_shape,
            line_width=line_width)
        pm.delete(shape_ref_duplicate)
    select_items(selected_items, replace=True)
