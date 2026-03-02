import functools
import traceback
from maya import cmds

from smks_core.src.smks_utils.logging import LOGGER


def undoable(func):
    """Decorator that allows undoing any given function in a single undo."""

    @functools.wraps(func)
    def inner(*args, **kwargs):
        cmds.undoInfo(openChunk=True)
        result = None
        try:
            result = func(*args, **kwargs)
        except Exception as e:
            cmds.undoInfo(closeChunk=True)
            if cmds.undoInfo():
                cmds.undo()
            raise
        cmds.undoInfo(closeChunk=True)
        return result
    return inner


def multi(func):
    """
    Decorator that allows using a function on a list instead of a single
    argument.
    """
    def inner(items, *args, **kwargs):
        multi_result = []
        for item in items:
            try:
                result = func(item, *args, **kwargs)
                multi_result.append(result)
            except Exception as e:
                LOGGER.warning(str(e))
                cmds.undoInfo(closeChunk=True)
                if cmds.undoInfo():
                    cmds.undo()
                traceback.print_exc()
                raise

    inner.__name__ = func.__name__
    inner.__doc__ = func.__doc__
    try:
        return inner
    except Exception:
        raise


def undoable_break(func):
    """
    Decorator that allows undoing the entire function in a single undo chunk.
    """
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        cmds.undoInfo(openChunk=True)
        try:
            return func(*args, **kwargs)
        finally:
            cmds.undoInfo(closeChunk=True)

    return wrapper


def warn_symmetry(func):
    """
    Display a warning if symmetric modelling is active when running the
    decorated function.
    """
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        sym_on = cmds.symmetricModelling(q=True)
        result = func(*args, **kwargs)
        if sym_on:
            LOGGER.warning(
                'Symmetry is active and selection may be symmetrized.')
        return result

    return wrapper
