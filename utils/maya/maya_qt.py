from smks_core.utils.python import logging_tools
import maya.cmds as mc


LOGGER = logging_tools.get_smks_core_logger()

# def undoable(func):
#     """Pack the entire function exectution into a single undoChunk."""
#     def inner(*args, **kwargs):
#         LOGGER.debug(
#             "Applying 'undoable' decorator to func: {}...".format(
#                 func.__name__))
#         mc.undoInfo(openChunk=True)
#         try:
#             func(*args, **kwargs)
#         finally:
#             mc.undoInfo(closeChunk=True)
#     inner.__name__ = func.__name__
#     inner.__doc__ = func.__doc__
#     return inner


def warn_symmetry(func):
    """
    Display a warning if symmetric modelling is active when running the
    decorated function.
    """
    def inner(*args, **kwargs):
        LOGGER.debug(
            "Applying 'warn_symmetry' decorator to func: {}...".format(
                func.__name__))
        sym_on = mc.symmetricModelling(q=True)
        try:
            func(*args, **kwargs)
        finally:
            if sym_on:
                LOGGER.warning(
                    'Symmetry is active and selection may be symmetrized.')
    inner.__name__ = func.__name__
    inner.__doc__ = func.__doc__
    return inner
