"""Rigging Display Module."""
from smks_core.logging import LOGGER, SPACE
from smks_core.utils.maya import decorators, display
from smks_core.rigging import COLORS, DEFAULT_COLOR, COLOR_SPECIALS, SIDES
from smks_core.rigging import naming as rigging_name


@decorators.undoable
def set_auto_color(items):
    """Set auto color."""
    if not items:
        raise RuntimeError('Please provied items to set color of.')

    LOGGER.debug('Setting au color on {} items:'.format(len(items)))
    for item in items:
        LOGGER.debug('{}- {}'.format(SPACE, item))

        LOGGER.debug("{}Getting item's side...".format(SPACE * 2))
        side = rigging_name.get_item_side(item)
        if side not in SIDES:
            LOGGER.debug('{}Unrecognized side {}'.format(
                SPACE * 3, side))
            LOGGER.warning('Unrecognized side {}'.format(side))
        for part in COLOR_SPECIALS:
            if part in str(item):
                LOGGER.debug('{}- {}'.format(SPACE, item))
                side = 'special'
        LOGGER.debug('{}side: {}'.format(SPACE * 3, side))

        LOGGER.debug("{}Getting corresponding color...".format(SPACE * 2))
        color = COLORS.get(side, DEFAULT_COLOR)
        LOGGER.debug("{}Setting color: '{}'".format(SPACE * 3, color))
        display.set_color(item, color)
