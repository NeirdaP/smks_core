"""Rigging Display Module."""
from smks_core.logging import LOGGER, SPACE

from smks_core.utils.maya import decorators, display

from smks_core.rigging import COLORS, DEFAULT_COLOR, COLOR_SPECIALS, SupaSides
from smks_core.utils.maya.sides import SIDES
from smks_core.rigging import naming as rigging_name


@decorators.undoable
def set_auto_color(items):
    """Set auto color."""
    if not items:
        raise ValueError(f'Expected a list of items to set color on, '
                         f'got {items}.')

    LOGGER.debug(f'Setting au color on {len(items)} items:')
    for item in items:
        LOGGER.debug(f'{SPACE}- {item}')

        LOGGER.debug(f"{SPACE * 2}Getting item's side...")
        side = rigging_name.get_item_side(item)
        if side not in SIDES:
            LOGGER.debug(f'{SPACE * 3}Unrecognized side {side}')
            LOGGER.warning(f'Unrecognized side {side}')
        for part in COLOR_SPECIALS:
            if part in str(item):
                LOGGER.debug(f'{SPACE}- {item}')
                side = SupaSides.SPECIAL_CENTER
        LOGGER.debug(f'{SPACE * 3}side: {side}')

        LOGGER.debug(f"{SPACE * 2}Getting corresponding color...")
        color = COLORS.get(side, DEFAULT_COLOR)
        LOGGER.debug(f"{SPACE * 3}Setting color: '{color}'")
        display.set_color(item, color)
