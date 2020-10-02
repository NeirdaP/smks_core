import maya.cmds as mc
import logging


def undoable(func):
    """Decorator that allows undoing all given function in a single undo."""

    def inner(*args, **kwargs):
        logging.debug(
            "Applying 'undoable' decorator to func: {}...".format(
                func.__name__))
        mc.undoInfo(openChunk=True)
        try:
            return func(*args, **kwargs)
        except Exception:
            mc.undoInfo(closeChunk=True)
            mc.undo()
            raise
        mc.undoInfo(closeChunk=True)

    inner.__name__ = func.__name__
    inner.__doc__ = func.__doc__
    return inner


def undoable_break(func):
    """Decorator that allows undoing all given function in a single undo."""

    def inner(*args, **kwargs):
        logging.debug(
            "Applying 'undoable' decorator to func: {}...".format(
                func.__name__))
        mc.undoInfo(openChunk=True)
        try:
            func(*args, **kwargs)
        finally:
            mc.undoInfo(closeChunk=True)

    inner.__name__ = func.__name__
    inner.__doc__ = func.__doc__
    return inner
