import pymel.core as pm
from smks_core.logging import LOGGER, SPACE
import traceback


def undoable(func):
    """Decorator that allows undoing any given function in a single undo."""

    def inner(*args, **kwargs):
        pm.undoInfo(openChunk=True)
        result = None
        try:
            result = func(*args, **kwargs)
        except Exception as e:
            # LOGGER.warning(str(e))
            LOGGER.debug("{}Closing chunk...".format(SPACE))
            pm.undoInfo(closeChunk=True)
            if pm.undoInfo():
                pm.undo()
            # traceback.print_exc()
            raise e
        pm.undoInfo(closeChunk=True)
        LOGGER.debug('result {}'.format(result))
        return result
    inner.__name__ = func.__name__
    inner.__doc__ = func.__doc__
    return inner


def multi(func):
    """
    Decorator that allows using un function on a list instead of a single
    argument.
    """

    def inner(items, *args, **kwargs):
        multi_result = []
        for item in items:
            try:
                result = func(item, *args, **kwargs)
                LOGGER.debug('result {}'.format(result))
                multi_result.append(result)
            except Exception as e:
                LOGGER.warning(str(e))
                LOGGER.debug("{}Closing chunk...".format(SPACE))
                pm.undoInfo(closeChunk=True)
                if pm.undoInfo():
                    pm.undo()
                traceback.print_exc()
                raise e

    inner.__name__ = func.__name__
    inner.__doc__ = func.__doc__
    try:
        return inner
    except Exception as e:
        raise e


def undoable_break(func):
    """Decorator that allows undoing all given function in a single undo."""

    def inner(*args, **kwargs):
        pm.undoInfo(openChunk=True)
        try:
            func(*args, **kwargs)
        finally:
            pm.undoInfo(closeChunk=True)

    inner.__name__ = func.__name__
    inner.__doc__ = func.__doc__
    return inner
