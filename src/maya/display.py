"""Display Module."""
import operator
from typing import Union, Tuple, List

from maya import cmds
import pymel.core as pm

from smks_core.src.exceptions import NoShapeError
from smks_core.src.logging import LOGGER, SPACE
from smks_core.src.maya.constants import MAYA_COLORS, MAYA_COLOR_INDICES
from smks_core.src.maya.decorators import undoable
from smks_core.src.maya.exceptions import MayaNodeTypeError
from smks_core.src.maya.nodes.shapes.enums import MayaShapeType
from smks_core.src.maya.nodes.shapes.get.cmds import get_shapes
from smks_core.src.maya.nodes.utils import get_maya_type
from smks_core.src.maya.nodes.xforms.enums import MayaXform
from smks_core.src.python.object_types import check_type


def sorted_colors():
    """
    Print sorted colors.
    TODO - Remove or Finish Implementing
    """
    my_dict = {'a': 1,
               'b': 2,
               'c': 3,
               'd': 10,
               'e': 20,
               'f': 0,
               'g': 100,
               'h': 3}

    items_list = list(my_dict.items())
    items_list.sort(reverse=True)
    LOGGER.debug(items_list)

    sorted_x = sorted(list(my_dict.items()), key=operator.itemgetter(1))
    LOGGER.debug(sorted_x)
    for color in MAYA_COLORS:
        LOGGER.debug('{}- {}'.format(SPACE, color))


def display_hud_message(message_text: str, time: float=3.0):
    """Display given message as a HeadsUp Message."""
    assert isinstance(message_text, str), f'Expected a message of type str, ' \
                                          f'got: {type(message_text)}'
    cmds.headsUpMessage(message_text, time=time)


def get_color_index(queried_color: str) -> int:
    """Return Maya index matching with queried color name."""
    return MAYA_COLOR_INDICES.get(queried_color)


def get_color_name_from_index(queried_index):
    """Return color name  matching with queried Maya color index."""
    return MAYA_COLORS[queried_index][0]


def get_rgb_code_from_name(queried_color):
    """Return color name matching with queried Maya color index."""
    index = get_color_index(queried_color)
    return get_rgb_code_from_index(index)


def get_rgb_code_from_index(queried_index: int) -> Tuple[float, float, float]:
    """Return base 1 RGB code. matching with queried maya color index."""
    return MAYA_COLORS[queried_index][1]


def get_viewport_visiblity(items: List[str], mode=0):
    """Return items' viewport visibility."""
    visible_items = []
    invisible_items = []
    invisible_ancestors = []

    for item in items:
        long_name = cmds.ls(item, long=True)[0]
        visible = cmds.getAttr(f'{long_name}.v')
        if cmds.objectType(item) == 'joint':
            if cmds.getAttr(f"{item}.drawStyle"):
                visible = False
        if visible:
            ancestors = long_name.split('|')
            if ancestors:
                for ancestor in ancestors:
                    if ancestor in invisible_ancestors:
                        visible = False
                        if item not in invisible_items:
                            invisible_items.append(item)
                    else:
                        if cmds.objExists(ancestor):
                            attr = f'{ancestor}.v'
                            if not cmds.getAttr(attr):
                                visible = False
                                if ancestor not in invisible_ancestors:
                                    invisible_ancestors.append(ancestor)

        if visible:
            if item not in visible_items:
                visible_items.append(item)
        else:
            if item not in invisible_items:
                invisible_items.append(item)

    if mode == 0:
        return visible_items
    elif mode == 1:
        return invisible_items
    elif mode == 2:
        return invisible_ancestors


def get_index_color(item: str):
    """Return item's index color."""
    if not cmds.objExists(item):
        LOGGER.warning('item does not exist')
        return None

    color_index = None
    if cmds.getAttr(f'{item}.overrideEnabled'):
        color_index = cmds.getAttr(f'{item}.overrideColor')
    return color_index


def get_color(item: pm.nt.Transform):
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


def check_color_format(color: Union[Tuple, List]):
    """
    Args:
        color:

    Raises:
        TypeError: if color is not of type tuple or list.
        ValueError: if color is not of length 3.

    """
    check_type(color, (tuple, list), 'color')
    if not len(color) == 3:
        raise ValueError(f'Expected an rgb color with 3 components, '
                         f'got: {color}.')


def get_shapes_from_node_type(node: str) -> List[str]:
    """
    Args:
        node: maya node to get shapes from.

    Returns:
        List of shape names

    Raises:
        MayaNodeTypeError: if node is neither a transform nor a shape.
        NoShapeError: if not shape target could be identified from node.
    """
    check_type(node, str, 'item')

    if not cmds.objExists(node):
        raise ValueError(f'Expected an existing item, got: {node}')

    node_type = get_maya_type(node)

    if node_type in (MayaXform.TRANSFORM, MayaXform.JOINT):
        targets = get_shapes(node)
    elif node_type in MayaShapeType:
        targets = [node]
    else:
        raise MayaNodeTypeError('Expected either a geometry transform or a '
                                f'shape, got: {node_type}.')

    if not targets:
        raise NoShapeError(f'Expected targets, got: {targets}')
    return targets



def set_anim_color(item: str, rgb_color: Union[Tuple, List]):
    check_color_format(rgb_color)
    for shape in get_shapes_from_node_type(item):
        cmds.setAttr(f'{shape}.overrideEnabled', 1)
        cmds.setAttr(f'{shape}.overrideRGBColors', True)
        cmds.setAttr(f'{shape}.overrideColorRGB', *rgb_color)


def set_color_index(item: str, color_index: int):
    if color_index:
        cmds.setAttr(f'{item}.overrideEnabled', 1)
        cmds.setAttr(f'{item}.overrideColor', color_index)


def set_color(item: str, color_name: str):
    color_index = get_color_index(color_name)
    LOGGER.info(f'color_index: {color_index}')
    color_targets = get_shapes_from_node_type(item)
    LOGGER.info(f'color_targets: {color_targets}')
    for target in color_targets:
        set_color_index(f'{target}', color_index)


def copy_color_settings(source_item, destination_item):
    for attr in ('Enabled', 'Color', 'RGBColors', 'ColorRGB'):
        source_attr = pm.PyNode(f'{source_item}.override{attr}')
        destination_attr = pm.PyNode(f'{destination_item}.override{attr}')
        value = source_attr.get()
        destination_attr.set(value)
        # value = cmds.getAttr(f'{source_item}.override{attr}')
        # cmds.setAttr(f'{destination_item}.override{attr}', value)


def set_item_display_type(
        item, value, ignore_disabled=True, force=False,
        ignore_connected=False):
    if '.' in item:
        raise RuntimeError('Given item cannot be an attribute.')
    enabled_attr = f'{item}.overrideEnabled'
    display_type_attr = f'{item}.overrideDisplayType'

    # Unlock if required
    locked = []
    for _ in (enabled_attr, display_type_attr):
        state = cmds.getAttr(_, lock=True)
        if state and force:
            cmds.setAttr(_, lock=False)
            locked.append(_)

    if not cmds.getAttr(enabled_attr) and force:
        cmds.setAttr(enabled_attr, True)

    if cmds.getAttr(enabled_attr) and ignore_disabled:
        LOGGER.warning(f'{display_type_attr} has .overrideEnabled attribute '
                       f'off and is ignored. Use ignore_disabled=False to set '
                       f'override display type anyway.')
        return

    try:
        cmds.setAttr(display_type_attr, value)
    except Exception:
        if ignore_connected:
            pass
        else:
            raise

    # Relock if necessary
    if locked:
        for _ in locked:
            cmds.setAttr(_, lock=True)


@undoable
def set_items_display_type(items, value=0, ignore_disabled=True, force=False,
                           ignore_connected=False):
    """Set given items' display type to new_value."""
    for item in items:
        LOGGER.debug(f'{SPACE}- {item}')
        shapes = cmds.listRelatives(item, shapes=True, fullPath=True)
        if shapes:
            for shape in shapes:
                LOGGER.debug(f'{SPACE * 2}- {shape}')
                set_item_display_type(
                    shape, value,
                    ignore_disabled=ignore_disabled,
                    force=force, ignore_connected=ignore_connected)
        else:
            set_item_display_type(
                item, value,
                ignore_disabled=ignore_disabled,
                force=force, ignore_connected=ignore_connected)


def get_items_with_display_type():
    display_type_attrs = cmds.ls('*.overrideDisplayType')
    items = []
    for full_attr in display_type_attrs:
        item, attr = full_attr.split('.')
        if attr != 'overrideDisplayType':
            raise RuntimeError(f'Unexpected attribute name: {attr}')
        items.append(item)
    return items


def reset_items_display_type(search=2, replace=0, ignore_disabled=True):
    items = get_items_with_display_type()
    reset_items = []
    for item in items:
        attr = f'{item}.overrideDisplayType'
        if cmds.getAttr(attr) == search:
            set_item_display_type(item, replace,
                                  ignore_disabled=ignore_disabled)
            reset_items.append(item)
    return reset_items


def focus(items):
    pm.select(items, replace=True)
    pm.viewFit()
    pm.select(clear=True)


def display_shape(item: str, state=False) -> bool:
    """

    Args:
        item: item name
        state: visibility state of the shape you want to apply.

    Returns:
        True if done

    Raises:
        ValueError: if provided item is empty
    """
    if not item:
        raise ValueError(f'Expected an item, got: {item}.')
    shapes = cmds.listRelatives(item, shapes=True)
    for shape in shapes:
        cmds.setAttr(f'{shape}.visibility', state)
    return True


def display_shapes(items, state=False):
    if not items:
        raise ValueError('Expected a list with at least one item, got: '
                         f'{items}.')
    for item in items:
        display_shape(item=item, state=state)
    return True
