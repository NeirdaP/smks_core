from smks_core.logging import LOGGER
import maya.cmds as mc


def warn_symmetry(func):
    """
    Display a warning if symmetric modelling is active when running the
    decorated function.
    """
    def inner(*args, **kwargs):
        sym_on = mc.symmetricModelling(q=True)
        try:
            func(*args, **kwargs)
        finally:
            if sym_on:
                LOGGER.warning('Symmetry is active and selection may be '
                               'symmetrized.')
    inner.__name__ = func.__name__
    inner.__doc__ = func.__doc__
    return inner
