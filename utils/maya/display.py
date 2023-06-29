"""Display Moldule."""
from smks_core.logging import LOGGER, SPACE, Indent
import operator
import maya.cmds as mc
import pymel.core as pm
from . import decorators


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


MAYA_COLORS = [
    (MayaColorNames.GREY, (0.50, 0.50, 0.50)),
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
    (MayaColorNames.MAUVE, (0.63, 0.19, 0.42))
]


def sorted_colors():
    """Print sorted colors."""
    my_dict = {
        'a': 1,
        'b': 2,
        'c': 3,
        'd': 10,
        'e': 20,
        'f': 0,
        'g': 100,
        'h': 3,
    }

    items_list = list(my_dict.items())
    items_list.sort(reverse=True)
    LOGGER.debug(items_list)

    sorted_x = sorted(list(my_dict.items()), key=operator.itemgetter(1))
    LOGGER.debug(sorted_x)
    for color in MAYA_COLORS:
        LOGGER.debug('{}- {}'.format(SPACE, color))


def message(message_text, time=3.0):
    """Display given message as a HeadsUp Message."""
    assert isinstance(message_text, str), f'Expected a message of type str, ' \
                                          f'got: {type(message_text)}'
    mc.headsUpMessage(message_text, time=time)


def get_color_index(queried_color):
    """Return Maya index matching with queried color name."""
    index = None
    for color, rgb in MAYA_COLORS:
        if queried_color == color:
            index = MAYA_COLORS.index((color, rgb))
    return index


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
    LOGGER.debug('items: {}'.format(items))
    for item in items:
        LOGGER.debug('{}{}'.format(SPACE, item))

    visible_items = []
    invisible_items = []
    invisible_ancestors = []

    for item in items:
        LOGGER.debug('looking for item({}) long name...'.format(item))
        long_name = mc.ls(item, int=True)[0]
        LOGGER.debug('long_name: {}'.format(long_name))
        visible = mc.getAttr('{}.v'.format(long_name))
        if mc.objectType(item) == 'joint':
            if mc.getAttr("{}.drawStyle".format(item)):
                visible = False
        if visible:
            ancestors = long_name.split('|')
            if ancestors:
                LOGGER.debug('ancestors:')
                for ancestor in ancestors:
                    LOGGER.debug(ancestor)
                    if ancestor in invisible_ancestors:
                        visible = False
                        LOGGER.debug(
                            '{}ancestors {} is already declared as invisible'
                            .format(SPACE, ancestor))
                        if item not in invisible_items:
                            invisible_items.append(item)
                    else:
                        if mc.objExists(ancestor):
                            LOGGER.debug(
                                "Checking ancestor {}'s visibility..."
                                .format(ancestor))
                            attr = '{}.v'.format(ancestor)
                            if not mc.getAttr(attr):
                                LOGGER.debug(
                                    "{}visiblity is off".format(SPACE))
                                visible = False
                                LOGGER.debug(
                                    '{}Adding it to the list...'
                                    .format(SPACE))
                                if ancestor not in invisible_ancestors:
                                    invisible_ancestors.append(ancestor)
                                    LOGGER.debug(
                                        '{}ancestors {} has been added to the'
                                        'invisible_ancestors list'
                                        .format(SPACE, ancestor))
                                else:
                                    LOGGER.debug(
                                        '{}ancestor {} is already in the list.'
                                        .format(SPACE, ancestor))

        if visible:
            if item not in visible_items:
                visible_items.append(item)
        else:
            if item not in invisible_items:
                invisible_items.append(item)

    LOGGER.debug('\n')
    LOGGER.debug('invisible_items:')
    for invisible_item in invisible_items:
        LOGGER.debug('{}{}'.format(SPACE, invisible_item))

    LOGGER.debug('invisible_ancestors:')
    for invisible_ancestor in invisible_ancestors:
        LOGGER.debug('{}{}'.format(SPACE, invisible_ancestor))

    LOGGER.debug('visible_items:')
    for visible_item in visible_items:
        LOGGER.debug('{}{}'.format(SPACE, visible_item))

    LOGGER.debug(
        'visible_items: {}/{} .'.format(len(visible_items), len(items)))
    if mode == 0:
        return visible_items
    elif mode == 1:
        return invisible_items
    elif mode == 2:
        return invisible_ancestors


def get_index_color(item):
    """Return item's index color."""
    if not mc.objExists(item):
        LOGGER.warning('item does not exist')
        return None

    color_index = None
    if mc.getAttr('{}.overrideEnabled'.format(item)):
        color_index = mc.getAttr(
            '{}.overrideColor'.format(item))
    return color_index


def get_color(item):
    """
    Return item's overrideColor.

    preferrably transform's overrideColor.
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


def get_color_targets(item, indent=0):
    ind = Indent(indent)
    LOGGER.debug('{}Getting color targets from item \'{}\'...'.format(
        ind.nt(), item))
    if not pm.objExists(item):
        raise RuntimeError("Item '{}' does not exist.'".format(item))

    # shapes = pm.listRelatives(item, shapes=True, fullPath=True)
    # shapes = item.getShapes(fullPath=True)

    if isinstance(item, (pm.nt.Transform, pm.nt.Joint)):
        LOGGER.debug(
            '{} is either a transform or a joint. Getting it\'s shapes...'
            .format(item))
        shapes = item.getShapes()
        LOGGER.debug('{}shapes {}): '.format(ind.nt(1), len(shapes)))
        for shape in shapes:
            LOGGER.debug('{}- {}'.format(ind.nt(2), shape))
        return list(item.getShapes())
    else:
        return [item]


def set_color_index(item, color_index):
    if color_index:
        item.overrideEnabled.set(1)
        item.overrideColor.set(color_index)
    else:
        LOGGER.debug(f'Given color_index is {color_index} and override will be '
                     f'disabled.')


def set_color(item, color):
    LOGGER.debug(f'Setting {item} color to {color}')
    color_index = get_color_index(color)
    LOGGER.debug(f'color_index: {color_index}')
    color_targets = get_color_targets(item)
    LOGGER.debug(f'color_targets: {color_targets}')
    for target in color_targets:
        set_color_index(target, color_index)


def set_item_display_type(
        item, value, ignore_disabled=True, force=False,
        ignore_connected=False):
    if '.' in item:
        raise RuntimeError('Given item cannot be an attribute.')
    enabled_attr = f'{item}.overrideEnabled'
    display_type_attr = f'{item}.overrideDisplayType'
    LOGGER.debug(f'display_type_attr: {display_type_attr}')

    # Unlock if required
    locked = []
    for _ in (enabled_attr, display_type_attr):
        state = mc.getAttr(_, lock=True)
        if state and force:
            LOGGER.debug(f'{SPACE}Forcing unlock on {_} ...')
            mc.setAttr(_, lock=False)
            locked.append(_)

    if not mc.getAttr(enabled_attr) and force:
        mc.setAttr(enabled_attr, True)

    if mc.getAttr(enabled_attr) and ignore_disabled:
        LOGGER.warning(f'{display_type_attr} has .overrideEnabled attribute '
                       f'off and is ignored. Use ignore_disabled=False to set '
                       f'override display type anyway.')
        return

    try:
        LOGGER.debug(f'{SPACE}Setting {display_type_attr} to value: {value}')
        mc.setAttr(display_type_attr, value)
    except Exception as e:
        if ignore_connected:
            LOGGER.info(e)
        else:
            raise

    # Relock if necessary
    if locked:
        for _ in locked:
            LOGGER.info(f'{SPACE}Relocking {_} ...')
            mc.setAttr(_, lock=True)


@decorators.undoable
def set_items_display_type(
        items, value=0, ignore_disabled=True, force=False,
        ignore_connected=False):
    """Set given items' display type to new_value."""
    for item in items:
        LOGGER.debug(f'{SPACE}- {item}')
        shapes = mc.listRelatives(item, shapes=True, fullPath=True)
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
    display_type_attrs = mc.ls('*.overrideDisplayType')

    LOGGER.debug(f'Found {len(display_type_attrs)} overrideDisplayType '
                 f'attributes in current scene.')
    items = []
    for full_attr in display_type_attrs:
        item, attr = full_attr.split('.')
        if attr != 'overrideDisplayType':
            raise RuntimeError('Unexpected attribute name: {}'.format(attr))
        items.append(item)
    return items


def reset_items_display_type(search=2, replace=0, ignore_disabled=True):
    items = get_items_with_display_type()
    reset_items = []
    for item in items:
        attr = f'{item}.overrideDisplayType'
        if mc.getAttr(attr) == search:
            set_item_display_type(item, replace,
                                  ignore_disabled=ignore_disabled)
            reset_items.append(item)
    LOGGER.debug(f'Reset {len(reset_items)}/{len(items)} overrideDisplayType '
                 f'attributes')
    return reset_items


def focus(items):
    pm.select(items, replace=True)
    pm.viewFit()
    pm.select(clear=True)


def display_shape(item, state=False):
    if not item:
        LOGGER.info("Please provide an item to hide")
        return False
    shapes = mc.listRelatives(item, shapes=True)
    LOGGER.debug(f'shapes: {shapes}')
    for shape in shapes:
        action = 'Hiding'
        if state:
            action = 'Showing'
        LOGGER.debug(f"{action} shape '{shape}'...")
        mc.setAttr(f'{shape}.visibility', state)
    return True


def display_shapes(items, state=False):
    if not items:
        LOGGER.info("Please provide at least one item to hide")
        return False
    for item in items:
        display_shape(item=item, state=state)
    return True
