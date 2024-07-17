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


def _get_shape_color(shape, indent=0):
    LOGGER.info("{}Getting color_index...".format(SPACE * indent))
    color_index = pm.getAttr('{}.overrideColor'.format(shape))
    LOGGER.info('{}color_index: {}'.format(SPACE * (indent + 1), color_index))
    return color_index


def _set_shape_color(ref_shape, i, color_indexes, indent=0):
    LOGGER.info('{}Getting color_index for shape index: {}...'.format(
        SPACE * indent, i))
    if i in range(len(color_indexes)):
        LOGGER.info('{}index {} is within color_indexes range ({})'.format(
            SPACE * (indent + 1), i, len(color_indexes)))
        color_index = color_indexes[i]
    else:
        LOGGER.info('{}index {} is out of color_indexes range ({})'.format(
            SPACE * (indent + 1), i, len(color_indexes)))
        color_index = color_indexes[-1]
    LOGGER.info("{}Applying color index '{}' from 'color_indexes'...".format(
        SPACE * indent, color_index))
    set_color_index(ref_shape, color_index)


def _get_shape_scale(size, ref_size, scale, indent=0):
    LOGGER.info('{}Calculating size/ref_size ratio {}/{}...'.format(
        SPACE * indent, size, ref_size))
    ratio = float(size) / float(ref_size)
    LOGGER.info('{}ratio: {}'.format(SPACE * (indent + 1), ratio))

    scale = [s * ratio for s in scale]
    LOGGER.info('{}scale: {}'.format(SPACE * (indent + 1), scale))
    return scale


def _set_shape_scale(ref_shape, scale, allow_rescale=True, indent=0):
    if allow_rescale:
        LOGGER.info("{}Rescaling at value: '{}'...".format(
            SPACE * indent, scale))
        scale_shapes(ref_shape, scale=scale)
    else:
        LOGGER.info('{}Rescale is disabled!'.format(SPACE * 4))


def _set_shape_nice_name(ref_shape, item, indent=0):
    LOGGER.debug("{}Defining shape's nice_name...".format(SPACE * indent))
    nice_name = '{}Shape'.format(item.split('|')[-1])
    LOGGER.debug('{}nice_name: {}'.format(SPACE * (indent + 1), nice_name))

    LOGGER.debug("{}Renaming shape with nice_name'...".format(SPACE * indent))
    ref_shape = pm.rename(ref_shape, '{}#'.format(nice_name))
    LOGGER.info('{}ref_shape: {}'.format(SPACE * (indent + 1), ref_shape))
    return ref_shape


def _parent_shape(ref_shape, item):
    LOGGER.debug("{}Parenting to item '{}'...".format(SPACE * 4, item))
    ref_shape = pm.parent(ref_shape, item, r=True, s=True)[0]
    LOGGER.info('{}ref_shape: {}'.format(SPACE * 5, ref_shape))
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

            color_index = _get_shape_color(shape, indent=4)
            if color_index not in color_indexes:
                color_indexes.append(color_index)

            if smart_resize:
                # Get shape size
                shape_components = get_shape_atomic_components(shape)
                sizes.append(get_pivots_size(shape_components))
        if replace_shape:
            pm.delete(shapes)

    if color_indexes:
        LOGGER.info('{}Found {} color_index{}:'.format(
            SPACE, len(color_indexes), 'es' * (len(color_indexes) > 1)))
        for _ in color_indexes:
            LOGGER.info('{}- {}'.format(SPACE * 2, _))
    else:
        LOGGER.info('No color_indexes could be found from shapes.')

    size = DEFAULT_SIZE
    if sizes:
        LOGGER.info('{}sizes from smart_resize:'.format(SPACE))
        for _ in sizes:
            LOGGER.info('{}- {}'.format(SPACE * 2, _))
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
        LOGGER.debug("{}Getting scale from smart_resize...".format(SPACE))
        scale = _get_shape_scale(size, ref_size, scale, indent=2)

    # Parent ref_shapes ---------------------------------------------------
    for i, ref_shape in enumerate(ref_shapes):
        LOGGER.info("{}- '{}'".format(SPACE * 3, ref_shape))
        if scale != (1, 1, 1):
            _set_shape_scale(ref_shape, scale, indent=4)

        line_width = line_widths[i]
        LOGGER.info(f'line_width: {line_width}')
        ref_shape = _parent_shape(ref_shape, item, indent=4)
        ref_shape = _set_shape_nice_name(ref_shape, item, indent=4)
        if line_width is not None:
            LOGGER.info(f'Setting line_width: {line_width}...')
            ref_shape.lineWidth.set(line_width)

        if color_indexes:
            _set_shape_color(ref_shape, i, color_indexes, indent=5)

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
