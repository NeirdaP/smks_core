from typing import Union, Tuple, List

from maya import cmds
from pymel import core as pm
from pymel.core.nodetypes import Transform

from smks_core.src.colors.data_formats import Color
from smks_core.src.exceptions import NoShapeError
from smks_core.src.logging import LOGGER
from smks_core.src.maya.colors.utils import check_color_format
from smks_core.src.maya.nodes.dag.shapes.get.cmds import (
    get_shapes_from_node_type)
from smks_core.src.maya.nodes.naming.homonyms import check_homonyms
from smks_core.src.maya.scene._selection import get_selected_transforms
from smks_core.src.python.object_types import check_type


def get_index_color(item: str):
    """Return item's index color."""
    if not cmds.objExists(item):
        LOGGER.warning('item does not exist')
        return None

    color_index = None
    if cmds.getAttr(f'{item}.overrideEnabled'):
        color_index = cmds.getAttr(f'{item}.overrideColor')
    return color_index


def get_color(item: Transform):
    """
    Return item's overrideColor.

    preferably transform's overrideColor.
    else the first item's coloured shape.
    """
    # shapes = pm.listRelatives(item, shapes=True, fullPath=True)
    shapes = item.getShapes(fullPath=True)
    if item.overrideEnabled.get():
        return item.overrideColor.get()
    else:
        for shape in shapes:
            if shape.overrideEnabled.get():
                return shape.overrideColor.get()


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


def set_color(item: str, color: Union[int, Color]):
    color_targets = get_shapes_from_node_type(item)
    for target in color_targets:
        target_name = target
        LOGGER.info(f'target_name: {target_name}')
        if isinstance(color, int):
            # color_index = get_color_index(color)
            set_color_index(target_name, color)
        else:
            check_type(color, Color, 'color')
            set_color_rgb(target_name, color)


def set_color_on_transforms(transforms: List[Transform], color: Color):
    LOGGER.info(f'color: {color}')
    for item in transforms:
        try:
            set_color(item.name(long=True), color)
        except NoShapeError as e:
            LOGGER.warning(str(e))


def set_outliner_color(transforms: List[Transform], color: Color):
    for transform in transforms:
        cmds.setAttr(f'{transform}.useOutlinerColor', True)
        LOGGER.info(f'Settings {transform}\'s color to: {color}')
        cmds.setAttr(f'{transform}.outlinerColor', *color)


def set_anim_color(item: str, rgb_color: Union[Tuple, List]):
    check_color_format(rgb_color)
    for shape in get_shapes_from_node_type(item):
        cmds.setAttr(f'{shape}.overrideEnabled', 1)
        cmds.setAttr(f'{shape}.overrideRGBColors', True)
        cmds.setAttr(f'{shape}.overrideColorRGB', *rgb_color)


def set_color_rgb(item: str, color: Color):
    if not item:
        raise ValueError(f'Expected item, got: {item}')
    check_homonyms(item)
    check_type(color, Color, 'color')
    LOGGER.info(f'Setting color: {color} to item: {item}')
    cmds.setAttr(f'{item}.overrideEnabled', 1)
    cmds.setAttr(f'{item}.overrideRGBColors', True)
    cmds.setAttr(f'{item}.overrideColorRGB', *color.as_float_tuple())


def set_shapes_color_on_selected_transforms(color):
    transforms = get_selected_transforms()
    for transform in transforms:
        set_color(transform, color)
