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
