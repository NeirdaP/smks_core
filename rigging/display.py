"""Rigging Display Module."""
import logging
import maya.cmds
from smks_core.utils.maya import display
from . import lib, name as rigging_name


SPACE = ' ' * 4


def set_auto_color(items):
    """Set auto color."""
    if not items:
        raise RuntimeError('Please provied items to set color of.')

    maya.cmds.undoInfo(openChunk=True)
    try:
        logging.debug('Setting au color on {} items:'.format(len(items)))
        for item in items:
            logging.debug('{}- {}'.format(SPACE, item))

            logging.debug("{}Getting item's side...".format(SPACE * 2))
            side = rigging_name.get_item_side(item)
            if side not in lib.SIDES:
                logging.debug('{}Unrecognized side {}'.format(
                    SPACE * 3, side))
                logging.warning('Unrecognized side {}'.format(side))
            for part in lib.COLOR_SPECIALS:
                if part in item:
                    logging.debug('{}- {}'.format(SPACE, item))
                    side = 'special'
            logging.debug('{}side: {}'.format(SPACE * 3, side))

            logging.debug("{}Getting corresponding color...".format(SPACE * 2))
            color = lib.COLORS.get(side, lib.DEFAULT_COLOR)
            logging.debug("{}Setting color: '{}'".format(SPACE * 3, color))
            display.set_color(item, color)
    finally:
        maya.cmds.undoInfo(closeChunk=True)
