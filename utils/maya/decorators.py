import maya.cmds as mc
import logging

SPACE = ' ' * 4


def undoable(func):
    """Decorator that allows undoing all given function in a single undo."""

    def inner(*args, **kwargs):
        logging.debug("Applying 'undoable' decorator to func: {}...".format(
            func.__name__))
        logging.debug("{}Opening chunk...".format(SPACE))
        mc.undoInfo(openChunk=True)
        result = None
        try:
            result = func(*args, **kwargs)
        except Exception:
            logging.debug("{}Closing chunk...".format(SPACE))
            mc.undoInfo(closeChunk=True)
            if mc.undoInfo():
                mc.undo()
            raise
        logging.debug("{}Closing chunk...".format(SPACE))
        mc.undoInfo(closeChunk=True)

        logging.debug('result {}'.format(result))
        return result
    inner.__name__ = func.__name__
    inner.__doc__ = func.__doc__
    return inner


def undoable_break(func):
    """Decorator that allows undoing all given function in a single undo."""

    def inner(*args, **kwargs):
        logging.debug("Applying 'undoable' decorator to func: {}...".format(
            func.__name__))
        mc.undoInfo(openChunk=True)
        try:
            func(*args, **kwargs)
        finally:
            mc.undoInfo(closeChunk=True)

    inner.__name__ = func.__name__
    inner.__doc__ = func.__doc__
    return inner
