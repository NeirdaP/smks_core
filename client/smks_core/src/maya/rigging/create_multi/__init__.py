import traceback
from typing import List

import pymel.core as pm

from smks_core.src.logging.singletons import LOGGER
from smks_core.src.maths.vectors.data_formats import Vector3

from smks_core.src.maya.decorators import undoable
from smks_core.src.maya.naming_conventions.constants import \
    DEFAULT_NAMING_CONVENTION
from smks_core.src.maya.nodes.xforms.constants import (DEFAULT_SCALE,
                                                       MAYA_IDENTITY)
from smks_core.src.maya.nodes.xforms.pymel import create_transform

#  __  __       _ _   _
# |  \/  |_   _| | |_(_)
# | |\/| | | | | | __| |
# | |  | | |_| | | |_| |
# |_|  |_|\__,_|_|\__|_|
#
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
                multi_result.append(result)
            except Exception as e:
                LOGGER.warning(str(e))
                pm.undoInfo(closeChunk=True)
                if pm.undoInfo():
                    pm.undo()
                traceback.print_exc()
                raise

    inner.__name__ = func.__name__
    inner.__doc__ = func.__doc__
    try:
        return inner
    except Exception:
        raise


@undoable
def transform(
        core_names,
        matrices: List = None,
        naming_convention=DEFAULT_NAMING_CONVENTION,
        parent=None,
        side=None,
        scale: Vector3 = DEFAULT_SCALE):
    """
    Return a new joint item with a suffix _skin
    """
    valid_core_names_types = (list, tuple)
    if not isinstance(core_names, valid_core_names_types):
        raise TypeError(f'Expected core_names of type {valid_core_names_types}'
                        f', got {type(core_names)}')
    transforms = []

    if matrices is None:
        matrices = []

    for i, core_name in enumerate(core_names):
        if len(matrices) == len(core_names):
            matrix = matrices[i]
        else:
            matrix = list(MAYA_IDENTITY)
        new_transform = create_transform(
            core_name=core_name,
            matrix=matrix,
            naming_convention=naming_convention,
            parent=None,
            side=None,
            scale=scale)
        transforms.append(new_transform)
    return transforms
