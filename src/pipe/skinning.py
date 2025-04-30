import os
from pathlib import Path

from smks_core.src.logging import LOGGER
from smks_core.src.pipe.config import (SkinAction, DataTypesExtension,
                                       TaskType, DataType)
from smks_core.src.pipe.directories import (get_item_data_directory,
                                            get_skin_data_directory)
from smks_core.src.pipe.file_paths import (get_incremented_file_path,
                                           get_latest_file_path_from_directory)

from smks_core.src.python.file_paths import prepare_directory
from smks_core.src.python.json_tools import write_json_file


def should_increment(action, incremental_export):
    return action is SkinAction.EXPORT and incremental_export


def get_best_item_file_path(skin_data_directory: Path, item,
                            ext: str,
                            increment_state: bool=False,
                            file_suffix=None) -> Path:
    """

    Args:
        skin_data_directory:
        item:
        ext:
        increment_state: Set to True to return a non-existing incremented path
        file_suffix:

    Returns:

    """

    item_data_dir = get_item_data_directory(skin_data_directory, item)
    LOGGER.info(f'item_data_dir: {item_data_dir}')
    if increment_state:
        return get_incremented_file_path(item_data_dir, ext,
                                         file_suffix=file_suffix)
    return get_latest_file_path_from_directory(item_data_dir, ext)


def save_remap_dict_to_json_file(item, remap_dict, increment_state=True,
                                 ext=DataTypesExtension.SKIN):
    skin_data_directory = get_skin_data_directory(TaskType.RIG, DataType.SKIN)
    LOGGER.info(f'skin_data_directory: {skin_data_directory}')

    file_path =  get_best_item_file_path(skin_data_directory, item, ext,
                                         increment_state)

    head, tail = os.path.split(file_path)
    prepare_directory(head)
    write_json_file(remap_dict, file_path)


# def _mass_skin_action(items: list, action: str,
#                       incremental_export: bool=True, **kwargs):
#     """
#     Perform a skin action (import, export, restore skin weights) on several
#     items. If any exception occurs during the action on a specific item,
#     a report is printed.
#     Args:
#         items: items to perform the skin_action on.
#         action: Any valid SkinAction such as import or export.
#         incremental_export: Set to True to automatically increment the
#         export path during SkinAction.EXPORT. Default is True.
#         **kwargs:
#
#     Returns:
#
#     Raises:
#         Assert Error: if items argument is False.
#         RuntimeError: if action is not valid.
#
#     """
#     assert items, f'Expected items, got: {items}.'
#
#     if action not in VALID_ACTIONS:
#         raise RuntimeError(f'Expected a valid action from: {SkinAction}, got: '
#                            f'{action}.')
#
#     skin_data_directory = get_skin_data_directory(TaskType.RIG, DataType.SKIN)
#     LOGGER.info(f'skin_data_directory: {skin_data_directory}')
#
#     skin_function = get_function_from_skin_action(action)
#     increment_state = should_increment(action, incremental_export)
#
#     ext = DataTypesExtension.SKIN
#     assert isinstance(ext, str), ('Expected an extension of type str, got: '
#                                   f'{ext} of type (type: {type(ext)})')
#
#     report = MassSkinActionReport(len(items), action)
#     for item in items:
#         file_path = _get_best_item_file_path(skin_data_directory, item, ext,
#                                              increment_state)
#         _skin_action(item, skin_function, file_path, report, **kwargs)
#     report.print_final_report()
