import os
from typing import Callable

from pymel.core.nodetypes import Transform

from smks_core.exceptions import MissingInfluencesError
from smks_core.file.exceptions import FileExtensionError
from smks_core.logging import LOGGER
from smks_core.logging.reports import MassSkinActionReport

from smks_core.maya.deformers.skin_clusters.tools import (
    export_skin_weights_to_file, import_skin_weights_from_file)
from smks_core.pipe.config import (SkinAction, DataTypesExtension, TaskType,
                                   DataType, VALID_ACTIONS)
from smks_core.pipe.directories import (get_item_data_directory,
                                        get_skin_data_directory)
from smks_core.pipe.file_paths import (get_incremented_file_path,
                                       get_latest_file_path_from_directory)
from smks_core.python.file_paths import prepare_directory
from smks_core.python.json_tools import write_json_file


def should_increment(action, incremental_export):
    return action is SkinAction.EXPORT and incremental_export


def get_function_from_skin_action(skin_action: str) -> Callable:
    """

    Args:
        skin_action:

    Returns: either an import or export skin weights function.

    """

    action_to_function = {SkinAction.IMPORT : import_skin_weights_from_file,
                          SkinAction.EXPORT : export_skin_weights_to_file,
                          SkinAction.RESTORE: import_skin_weights_from_file}
    if not action_to_function:
        raise RuntimeError(f'Expected a function from skin_action: '
                           f'{skin_action}, got: {action_to_function}')
    return action_to_function.get(skin_action)


def _get_best_item_file_path(skin_data_directory, item,
                             ext: str,
                             increment_state: bool=False):
    item_data_dir = get_item_data_directory(skin_data_directory, item)
    if increment_state:
        return get_incremented_file_path(item_data_dir, ext)
    return get_latest_file_path_from_directory(item_data_dir, ext)


def _skin_action(item: Transform, skin_function, file_path, report,
                 remap_dict=None, **kwargs):
    """
    Perform a skin_action on a unique item.
    Args:
        item:
        skin_function:
        file_path:
        report:
        **kwargs:

    Returns:

    Raises:
        MissingInfluencesError: If some influences

    """
    try:
        skin_function(item, file_path, remap_dict=remap_dict, **kwargs)
        success_message = (item, file_path)
        report.add_success(success_message)
    except (NameError, FileNotFoundError, IndexError, FileExtensionError) as e:
        LOGGER.error(str(e))
        report.add_exception(item, file_path, message=str(e))
    except MissingInfluencesError as e:
        report.add_exception(item, file_path, message=str(e))
        raise e

def save_remap_dict_to_json_file(item, remap_dict, increment_state=True,
                                 ext=DataTypesExtension.SKIN):
    skin_data_directory = get_skin_data_directory(TaskType.RIG, DataType.SKIN)
    LOGGER.info(f'skin_data_directory: {skin_data_directory}')

    file_path =  _get_best_item_file_path(skin_data_directory, item, ext,
                                          increment_state)

    head, tail = os.path.split(file_path)
    prepare_directory(head)
    write_json_file(remap_dict, file_path)


def _mass_skin_action(items: list, action: str,
                      incremental_export: bool=True, **kwargs):
    """
    Perform a skin action (import, export, restore skin weights) on several
    items. If any exception occurs during the action on a specific item,
    a report is printed.
    Args:
        items: items to perform the skin_action on.
        action: Any valid SkinAction such as import or export.
        incremental_export: Set to True to automatically increment the
        export path during SkinAction.EXPORT. Default is True.
        **kwargs:

    Returns:

    Raises:
        Assert Error: if items argument is False.
        RuntimeError: if action is not valid.

    """
    assert items, f'Expected items, got: {items}.'

    if action not in VALID_ACTIONS:
        raise RuntimeError(f'Expected a valid action from: {SkinAction}, got: '
                           f'{action}.')

    skin_data_directory = get_skin_data_directory(TaskType.RIG, DataType.SKIN)
    LOGGER.info(f'skin_data_directory: {skin_data_directory}')

    skin_function = get_function_from_skin_action(action)
    increment_state = should_increment(action, incremental_export)

    ext = DataTypesExtension.SKIN
    assert isinstance(ext, str), ('Expected an extension of type str, got: '
                                  f'{ext} of type (type: {type(ext)})')

    report = MassSkinActionReport(len(items), action)
    for item in items:
        file_path = _get_best_item_file_path(skin_data_directory, item, ext,
                                             increment_state)
        _skin_action(item, skin_function, file_path, report, **kwargs)
    report.print_final_report()
