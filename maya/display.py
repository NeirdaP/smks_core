"""Display Moldule."""
import operator

from maya import cmds
import pymel.core as pm

from smks_core.logging import LOGGER, SPACE
from smks_core.maya.decorators import undoable


class MayaColorNames:
    GREY = "grey"
    BLACK = "black"
    DARK_GREY = "dark grey"
    LIGHT_GREY = "light grey"
    DARK_RED = "dark red"
    DARK_BLUE = "dark blue"
    BLUE = "blue"
    DARK_GREEN = "dark green"
    DARK_PURPLE = "dark purple"
    FUCHSIA = "fuchsia"
    BROWN = "brown"
    DARK_BROWN = "dark brown"
    BROWN_RED = "brown red"
    RED = "red"
    GREEN = "green"
    FADE_BLUE = "fade blue"
    WHITE = "white"
    YELLOW = "yellow"
    LIGHT_BLUE = "light blue"
    LIGHT_GREEN = "light green"
    PINK = "pink"
    ORANGE = "orange"
    LIGHT_YELLOW = "light yellow"
    FADE_GREEN = "fade green"
    LIGHT_BROWN = "light brown"
    KHAKI = "khaki"
    GRASS_GREEN = "grass green"
    BLUE_GREEN = "blue green"
    TURQUOISE = "turquoise"
    LIGHT_FADE_BLUE = "light fade blue"
    PURPLE = "purple"
    MAUVE = "mauve"


MAYA_COLORS = [(MayaColorNames.GREY, (0.50, 0.50, 0.50)),
               (MayaColorNames.BLACK, (0.00, 0.00, 0.00)),
               (MayaColorNames.DARK_GREY, (0.25, 0.25, 0.25)),
               (MayaColorNames.LIGHT_GREY, (0.50, 0.50, 0.50)),
               (MayaColorNames.DARK_RED, (0.61, 0.00, 0.16)),
               (MayaColorNames.DARK_BLUE, (0.00, 0.02, 0.38)),
               (MayaColorNames.BLUE, (0.00, 0.00, 1.00)),
               (MayaColorNames.DARK_GREEN, (0.00, 0.27, 0.10)),
               (MayaColorNames.DARK_PURPLE, (0.15, 0.00, 0.26)),
               (MayaColorNames.FUCHSIA, (0.78, 0.00, 0.78)),
               (MayaColorNames.BROWN, (0.54, 0.28, 0.20)),
               (MayaColorNames.DARK_BROWN, (0.25, 0.14, 0.12)),
               (MayaColorNames.BROWN_RED, (0.60, 0.15, 0.00)),
               (MayaColorNames.RED, (1.00, 0.00, 0.00)),
               (MayaColorNames.GREEN, (0.00, 1.00, 0.00)),
               (MayaColorNames.FADE_BLUE, (0.00, 0.25, 0.60)),
               (MayaColorNames.WHITE, (1.00, 1.00, 1.00)),
               (MayaColorNames.YELLOW, (1.00, 1.00, 0.00)),
               (MayaColorNames.LIGHT_BLUE, (0.39, 0.86, 1.00)),
               (MayaColorNames.LIGHT_GREEN, (0.26, 1.00, 0.64)),
               (MayaColorNames.PINK, (1.00, 0.69, 0.69)),
               (MayaColorNames.ORANGE, (0.89, 0.67, 0.47)),
               (MayaColorNames.LIGHT_YELLOW, (1.00, 1.00, 0.39)),
               (MayaColorNames.FADE_GREEN, (0.00, 0.60, 0.33)),
               (MayaColorNames.LIGHT_BROWN, (0.63, 0.42, 0.19)),
               (MayaColorNames.KHAKI, (0.62, 0.63, 0.19)),
               (MayaColorNames.GREEN, (0.41, 0.63, 0.19)),
               (MayaColorNames.BLUE_GREEN, (0.19, 0.63, 0.36)),
               (MayaColorNames.TURQUOISE, (0.19, 0.63, 0.63)),
               (MayaColorNames.LIGHT_FADE_BLUE, (0.19, 0.40, 0.63)),
               (MayaColorNames.PURPLE, (0.43, 0.19, 0.63)),
               (MayaColorNames.MAUVE, (0.63, 0.19, 0.42))]


MAYA_COLOR_INDICES = {color: i for i, (color, rgb) in enumerate(MAYA_COLORS)}


def sorted_colors():
    """Print sorted colors."""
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


def display_hud_message(message_text, time=3.0):
    """Display given message as a HeadsUp Message."""
    assert isinstance(message_text, str), f'Expected a message of type str, ' \
                                          f'got: {type(message_text)}'
    cmds.headsUpMessage(message_text, time=time)


def get_color_index(queried_color):
    """Return Maya index matching with queried color name."""
    return MAYA_COLOR_INDICES.get(queried_color)


def get_color_name_from_index(queried_index):
    """Return color name  matching with queried Maya color index."""
    return MAYA_COLORS[queried_index][0]


def get_rgb_code_from_name(queried_color):
    """Return color name  matching with queried Maya color index."""
    index = get_color_index(queried_color)
    return get_rgb_code_from_index(index)


def get_rgb_code_from_index(queried_index):
    """Return base 1 RGB code. matching with queried maya color index."""
    return MAYA_COLORS[queried_index][1]


def get_viewport_visiblity(items, mode=0):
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


def get_index_color(item):
    """Return item's index color."""
    if not cmds.objExists(item):
        LOGGER.warning('item does not exist')
        return None

    color_index = None
    if cmds.getAttr(f'{item}.overrideEnabled'):
        color_index = cmds.getAttr(f'{item}.overrideColor')
    return color_index


def get_color(item):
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


def check_color_format(color):
    color_type = type(color)
    assert type(color) in (tuple, list), (f'Expected a color of type '
                                          f'tuple, list, got: '
                                          f'{color_type}')
    assert len(color) == 3, ('Expected an rgb color with 3 components, '
                             f'got: {color}.')


def get_color_targets(item):
    assert pm.objExists(item), f'Expected an existing item, got: {item}'
    if isinstance(item, (pm.nt.Transform, pm.nt.Joint)):
        return list(item.getShapes())
    else:
        return [item]


def set_anim_color(item, color):
    check_color_format(color)

    color_targets = get_color_targets(item)
    for target in color_targets:
        target.overrideEnabled.set(1)
        target.overrideRGBColors.set(True)
        target.overrideColorRGB.set(color)


def set_color_index(item, color_index):
    if color_index:
        item.overrideEnabled.set(1)
        item.overrideColor.set(color_index)


def set_color(item, color):
    color_index = get_color_index(color)
    color_targets = get_color_targets(item)
    for target in color_targets:
        set_color_index(target, color_index)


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


def display_shape(item, state=False):
    assert item, f'Expected an item, got: {item}.'
    shapes = cmds.listRelatives(item, shapes=True)
    for shape in shapes:
        cmds.setAttr(f'{shape}.visibility', state)
    return True


def display_shapes(items, state=False):
    assert items, f'Expected a list with at least one item, got: {items}.'
    for item in items:
        display_shape(item=item, state=state)
    return True
