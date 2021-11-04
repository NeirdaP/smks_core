# import maya.cmds as mc
import pymel.core as pm
from smks_core.utils.python import logging_tools

SPACE = ' ' * 4
LOGGER = logging_tools.get_smks_core_logger()


def undoable(func):
    """Decorator that allows undoing all given function in a single undo."""

    def inner(*args, **kwargs):
        # LOGGER.debug("Applying 'undoable' decorator to func: {}...".format(
        #     func.__name__))
        # LOGGER.debug("{}Opening chunk...".format(SPACE))
        pm.undoInfo(openChunk=True)
        result = None
        try:
            result = func(*args, **kwargs)
        except Exception:
            LOGGER.debug("{}Closing chunk...".format(SPACE))
            pm.undoInfo(closeChunk=True)
            if pm.undoInfo():
                pm.undo()
            raise
        # LOGGER.debug("{}Closing chunk...".format(SPACE))
        pm.undoInfo(closeChunk=True)

        LOGGER.debug('result {}'.format(result))
        return result
    inner.__name__ = func.__name__
    inner.__doc__ = func.__doc__
    return inner


def undoable_break(func):
    """Decorator that allows undoing all given function in a single undo."""

    def inner(*args, **kwargs):
        # LOGGER.debug("Applying 'undoable' decorator to func: {}...".format(
        #     func.__name__))
        pm.undoInfo(openChunk=True)
        try:
            func(*args, **kwargs)
        finally:
            pm.undoInfo(closeChunk=True)

    inner.__name__ = func.__name__
    inner.__doc__ = func.__doc__
    return inner
