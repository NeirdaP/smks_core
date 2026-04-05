# Maya
from maya import cmds

# Pymel
from pymel import core as pm
from pymel.core.nodetypes import Transform

# Core - Utils
from smks_core.src.smks_utils.python import check_type
from smks_core.src.smks_utils.colors import Color
from smks_core.src.smks_utils.logging import LOGGER


def get_index_color(item: str):
    """Return item's index color."""
    if not cmds.objExists(item):
        LOGGER.warning('item does not exist')
        return None

    color_index = None
    if cmds.getAttr(f'{item}.overrideEnabled'):
        color_index = cmds.getAttr(f'{item}.overrideColor')
    return color_index


def get_color(item: str):
    """
    Return item's overrideColor.

    preferably transform's overrideColor.
    else the first item's coloured shape.
    """
    if cmds.getAttr(f"{item}.overrideEnabled"):
        return cmds.getAttr(f"{item}.overrideColor")

    shapes = cmds.listRelatives(item, shapes=True, fullPath=True) or []
    colors = []
    for shape in shapes:
        if cmds.getAttr(f"{shape}.overrideEnabled"):
            color = cmds.getAttr(f"{shape}.overrideColor")
            colors.append(color)
            return color  # Return first found color assuming item has one.


    LOGGER.info(f'{colors=}')
    if len(colors) > 1:  #
        # TODO - Implement multi colors?
        raise NotImplementedError('Please implement multi shapes feature.')


def set_color_index(item: str, color_index: int):
    check_type(color_index, int, 'color_index')
    if color_index:
        cmds.setAttr(f'{item}.overrideEnabled', 1)
        cmds.setAttr(f'{item}.overrideColor', color_index)


def copy_color_settings(source_item, destination_item):
    for attr in ('Enabled', 'Color', 'RGBColors', 'ColorRGB'):
        source_attr = pm.PyNode(f'{source_item}.override{attr}')
        destination_attr = pm.PyNode(f'{destination_item}.override{attr}')
        value = source_attr.get()
        destination_attr.set(value)
        # value = cmds.getAttr(f'{source_item}.override{attr}')
        # cmds.setAttr(f'{destination_item}.override{attr}', value)


def set_node_outliner_color(transforms: list[str], color: Color):
    for transform in transforms:
        cmds.setAttr(f'{transform}.useOutlinerColor', True)
        LOGGER.info(f'Settings {transform}\'s color to: {color}')
        cmds.setAttr(f'{transform}.outlinerColor', *color)


def check_color_format(color: Color):
    """
    Args:
        color:

    Raises:
        TypeError: if color is not of type tuple or list.
        ValueError: if color is not of length 3.

    """
    check_type(color, Color, 'color')
    if not len(color.as_float) == 3:
        raise ValueError(f'Expected an rgb color with 3 components, '
                         f'got: {color}.')
