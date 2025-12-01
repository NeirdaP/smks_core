import maya.cmds as mc


from smks_core.src.smks_utils.logging.constants import SPACE
from smks_core.src.smks_utils.logging import LOGGER

from smks_core.src.maya.decorators import undoable
from smks_core.src.maya.core.nodes.dag.shapes.colors.utils import set_color
from smks_core.src.maya.rigging.constants import DEFAULT_COLOR, COLORS
from smks_core.src.projects.HPS.hps_tools import get_item_side


@undoable
def set_auto_color(items):
    """Set auto color."""
    if not items:
        raise RuntimeError('Please provide items to set color of.')

    LOGGER.debug('Setting auto color on {} items:'.format(len(items)))
    for item in items:
        LOGGER.debug('{}- {}'.format(SPACE, item))

        LOGGER.debug("{}Getting item's side...".format(SPACE * 2))
        side = get_item_side(item)
        LOGGER.debug("{}side: '{}'".format(SPACE * 3, side))

        LOGGER.debug("{}Getting corresponding color...".format(SPACE * 2))
        color = COLORS.get(side, DEFAULT_COLOR)
        LOGGER.debug("{}Setting color: '{}'".format(SPACE * 3, color))
        set_color(item, color)


def add_to_display_layer(items, layer_name, color_index=None):
    if not mc.objExists(layer_name):
        layer = mc.createDisplayLayer(
            items, name=layer_name, number=1, empty=True)
        LOGGER.debug('Created new display layer {}'.format(layer))
    layer_type = mc.objectType(layer_name)
    if layer_type != 'displayLayer':
        LOGGER.warning('layer_name is of type: {}'.format(layer_type))
        raise RuntimeError('Given layer name is not a displayLayer')
    else:
        layer = layer_name

    mc.editDisplayLayerMembers(layer, items, noRecurse=True)
    if color_index:
        mc.setAttr('{}.color'.format(layer), color_index)
    return layer
