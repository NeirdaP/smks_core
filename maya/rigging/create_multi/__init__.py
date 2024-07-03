import traceback
import pymel.core as pm

from smks_core.logging import LOGGER, get_

from smks_core.maya.decorators import undoable
from smks_core.maya.rigging.create.transforms import create_transform
from smks_core.maya.xforms.constants import IDENTITY

from smks_core.maya.rigging.constants import DEFAULT_SCALE
from smks_core.maya.naming_conventions import DEFAULT_NAMING_CONVENTION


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
                raise e

    inner.__name__ = func.__name__
    inner.__doc__ = func.__doc__
    try:
        return inner
    except Exception as e:
        raise e


@undoable
def transform(
        core_names,
        matrices=[],
        naming_convention=DEFAULT_NAMING_CONVENTION,
        parent=None,
        side=None,
        scale=DEFAULT_SCALE):
    """
    Return a new joint item with a suffix _skin
    """
    valid_core_names_types = (list, tuple)
    if not isinstance(core_names, valid_core_names_types):
        raise TypeError('Expected core_names of type {}, got {}'.format(
            valid_core_names_types, type(core_names)))
    transforms = []
    for i, core_name in enumerate(core_names):
        if len(matrices) == len(core_names):
            matrix = matrices[i]
        else:
            matrix = list(IDENTITY)
        new_transform = create_transform(
            core_name=core_name,
            matrix=matrix,
            naming_convention=naming_convention,
            parent=None,
            side=None,
            scale=scale)
        transforms.append(new_transform)
    return transforms


def get_core_name_for_i_in_list(i: int, core_names: list):
    """
    Returns a core name based on the index and list of core names.

    Parameters:
    i (int): Index for the core name.
    core_names (list of str): List of core names.

    Returns:
    str or None: Core name or None if the list is empty.

    - If core_names is empty, returns None.
    - If core_names has one item, appends i to it.
    - Otherwise, returns the core name at index i.

    Logs the core name using LOGGER.
    """
    LOGGER.info(f'Getting core_name from i: {i} and core_names: {core_names}')
    if not core_names:
        core_name = None
    elif len(core_names) == 1:
        core_name = f'{core_names[0]}{i}'
    else:
        core_name = core_names[i]
    LOGGER.info(f'{get_(1)}returning core_name: {core_name}')
    return core_name
