"""Update Item Shape."""
import logging
import maya.cmds
from supa.tools.lib.py_tools.maya import name, selection, xforms
from supa.tools.lib.py_tools.maya import display, shapes as maya_shapes
from . import lib


SPACE = ' ' * 4


def add_shape_to_item(
        item, ref_shape_item,
        replace_shape=False,
        scale=(1, 1, 1),
        smart_resize=False):
    """Add Shape To Item."""
    maya.cmds.undoInfo(openChunk=True)
    try:
        logging.debug(
            "Adding ref_shape_item's '{}' shapes to item '{}'..."
            .format(ref_shape_item, item))
        shapes = maya_shapes.get_shapes(item)

        # Get previous color indexes and sizes --------------------------------
        color_indexes = []
        sizes = []
        if shapes:
            for shape in shapes:
                logging.debug('{}- {}'.format(SPACE * 3, shape))

                if not name.check_homonyms(shape):
                    raise RuntimeError(
                        'shape is not valid. Please check script editor.')

                color_index = maya.cmds.getAttr(
                    '{}.overrideColor'.format(shape))
                if color_index not in color_indexes:
                    color_indexes.append(color_index)

                if smart_resize:
                    logging.debug('smart_resize is on...')
                    # Get shape size
                    shape_components = maya_shapes.get_shape_atomic_components(
                        shape)
                    sizes.append(xforms.get_pivots_size(shape_components))
            if replace_shape:
                maya.cmds.delete(shapes)

        if color_indexes:
            logging.debug('{}color_indexes'.format(SPACE))
            for _ in color_indexes:
                logging.debug('{}- {}'.format(SPACE * 2, _))
        else:
            logging.debug('No color_indexes could be found from shapes.')

        size = lib.DEFAULT_SIZE
        if sizes:
            logging.debug('{}sizes'.format(SPACE))
            for _ in sizes:
                logging.debug('{}- {}'.format(SPACE * 2, _))
            size = max(sizes)
        else:
            logging.debug('No sizes could be found from shapes.')
        # ---------------------------------------------------------------------

        # Create ref_shapes ---------------------------------------------------
        ref_duplicate = maya.cmds.duplicate(
            ref_shape_item, rr=True, rc=True)[0]
        ref_shapes = maya_shapes.get_shapes(ref_duplicate)
        ref_sizes = []
        for shape in ref_shapes:
            shape_components = maya_shapes.get_shape_atomic_components(shape)
            ref_sizes.append(xforms.get_pivots_size(shape_components))

        ref_size = max(ref_sizes)

        if ref_size and size > ref_size:
            logging.debug('Calculating ratio {}/{}...'.format(size, ref_size))
            ratio = float(size) / float(ref_size)
            logging.debug('ratio: {}'.format(ratio))
            scale = [s * ratio for s in scale]

        allow_rescale = False
        # Parent ref_shapes ---------------------------------------------------
        for i, ref_shape in enumerate(ref_shapes):
            logging.debug("{}- '{}'".format(SPACE * 3, ref_shape))
            if scale != (1, 1, 1):
                if allow_rescale:
                    logging.debug(
                        "{}Rescaling at scale '{}'...".format(
                            SPACE * 4, scale))
                    maya_shapes.scale_shapes(ref_shape, scale=scale)
                else:
                    logging.debug('Rescale if not allowed!')
            logging.debug("{}Parenting to item '{}'...".format(SPACE, item))
            ref_shape = maya.cmds.parent(ref_shape, item, r=True, s=True)[0]
            logging.debug('ref_shape: {}'.format(ref_shape))
            nice_name = '{}Shape'.format(item.split('|')[-1])
            logging.debug('nice_name: {}'.format(nice_name))
            maya.cmds.rename(ref_shape, '{}#'.format(nice_name))

            if color_indexes:
                logging.debug(
                    "Applying color index '{}' from 'color_indexes'...".format(
                        i))
                try:
                    display.set_color_index(ref_shape, color_indexes[i])
                except Exception:
                    message = ("Index '{}' is out of range".format(i))
                    logging.warning(message)
                    # raise IndexError(message)

        maya.cmds.delete(ref_duplicate)
    finally:
        maya.cmds.undoInfo(closeChunk=True)


def add_shape_to_items(items, ref_shape_item, replace_shape=False):
    """Add Shape To Items."""
    maya.cmds.undoInfo(openChunk=True)
    try:
        for item in items:
            add_shape_to_item(
                item, ref_shape_item, replace_shape=replace_shape)
        maya.cmds.delete(ref_shape_item)
    finally:
        maya.cmds.undoInfo(closeChunk=True)


def update_items_shape(
        items, shape_ref_item, replace_shape=True, mirror_axis='None',
        scale=(1, 1, 1)):
    """Update Items Shape."""
    logging.debug('Start...')
    selected_items = selection.get_selected_items()
    for item in items:
        shape_ref_duplicate = maya.cmds.duplicate(
            shape_ref_item, rr=True, rc=True)[0]
        if scale != (1, 1, 1):
            maya_shapes.scale_shapes(shape_ref_duplicate, scale=scale)
        add_shape_to_item(
            item, shape_ref_duplicate, replace_shape=replace_shape)
        maya.cmds.delete(shape_ref_duplicate)
    selection.select_items(selected_items, replace=True)
