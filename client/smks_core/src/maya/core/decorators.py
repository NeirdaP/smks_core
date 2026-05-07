import functools
from functools import wraps
from maya import cmds

from smks_core.src.smks_utils.logging import LOGGER


def ignore_selection(func):
    """
    Decorator that ensures the wrapped function runs with an empty Maya
    selection (i.e., ignores current selection) and restores the previous
    selection afterward.
    """
    @wraps(func)
    def wrapper(*args, **kwargs):
        # Save current selection (normalize None → [])
        sel = cmds.ls(sl=True) or []
        try:
            cmds.select(clear=True)
            return func(*args, **kwargs)
        finally:
            # Restore previous selection
            try:
                if sel:
                    cmds.select(sel, r=True)
                else:
                    cmds.select(clear=True)
            except Exception as e:
                LOGGER.warning(
                    f'Unable to restore selection to its previous state: {e}'
                )
    return wrapper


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
