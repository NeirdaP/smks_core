from typing import Iterable, T, Type, Union

import smks_core.src.maya.core.nodes.dag.hierarchy
from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.pipe.kabaret.burrow.common import BurrowTask
from smks_core.src.pipe.kabaret.burrow.exceptions import NoBurrowTaskError
from smks_core.src.pipe.kabaret.exceptions import NoKabaretAssetError


def retrieve_current_burrow_task() -> BurrowTask:
    """
    Retrieve the current Kabaret task from the active Burrow session.

    The task is located by traversing the parent hierarchy of the
    current Kabaret session context until a Task object is found.

    Returns:
        BurrowTask: The current Kabaret task instance.

    Raises:
        NoBurrowTaskError: If no task can be found from the current
        session (e.g. when `find_closest_parent_of_type` fails).
    """
    try:
        from smks_studio.flow.common.dcc_scripts.maya.process.startup import (
            _SESSION)
        from smks_studio.flow.common.task import Task
        task = _find_closest_parent_of_type(_SESSION.kabaret_context, Task)
        return task
    except Exception as e:
        LOGGER.warning(f'Failed to retrieve current Kabaret task: {e}')
        raise NoBurrowTaskError('Unable to identify any burrow task from the '
                                'scene.')


def get_burrow_task_name(task: BurrowTask) -> str:
    """
    Return a string of given Kabaret task's name.
    """
    return task.name()


def get_maya_task_path(task: object, product=True) -> str:
    """
    Return either the default product path or the work path from given task
    Args:
        task: Burrow Task
        product: Set to True to return default Product path, Work otherwise

    Returns:
        file path
    """
    if product:
        return task.default_product().file_path()
    else:
        return task.get_default_work().file_path()


def get_path_basename_from_task(task):
    return task.path_basename()


def identify_asset_from_task(task):
    """
    Return current asset from Maya Kabaret current_task.
    """
    task = retrieve_current_burrow_task() if not task else task
    asset = _find_attr_in_flow(task, 'asset')
    if asset is None:
        raise NoKabaretAssetError('Unable to identify any BurrowAsset from '
                                 f'task: {task}')
    return asset


def _find_closest_parent_of_type(
        child: "flow.Object",
        object_types: Union[Iterable[T], Type[T]]) -> T:
    """
    Recursively finds the closest parent of the specified type in the flow
    hierarchy. Useful to reuse components in different depth so that you can
    still get the same parent.

    object_types can be a single type or a tuple of rigging
    Args:
        child:
        object_types:

    Returns:
        Closest parent of one of the specified type(s)
    """
    if child is None:
        return None
    parent = smks_core.src.maya.core.nodes.dag.hierarchy.parent

    if parent:
        if isinstance(parent, object_types):
            return parent
        return _find_closest_parent_of_type(parent, object_types)

    return None


def _find_attr_in_flow(kabaret_object, attribute_name):
    """
    codeauthor:: Steeve VINCENT <https://gitlab.com/firegreen>
    Check all parents to find an attribute corresponding to attribute_name
    Args:
        kabaret_object: object from which we check parents
        attribute_name: the name of attribute to find

    Returns:
        the corresponding attribute if it exists, None otherwise
    """
    while kabaret_object:
        try:
            return getattr(kabaret_object, attribute_name)
        except AttributeError:
            parent = smks_core.src.maya.core.nodes.dag.hierarchy.parent
            return _find_attr_in_flow(parent, attribute_name)
    return None


def add_selected_to_gpu_controller_set():
    from smks_studio.flow.common.dcc_scripts.maya.process.startup import (
        _SESSION)
    _SESSION.kabaret_context.add_to_gpu_controllers.run("OK")
