from smks_core.exceptions import MissingInfluencesError
from smks_core.file.exceptions import FileExtensionError
from smks_core.logging import LOGGER
from smks_core.logging.reports import MassSkinActionReport

from smks_core.maya.deformers.skin_clusters.tools import (
    export_skin, import_skin_weights_from_file)
from smks_core.pipe.config import (SkinAction, DataTypesExtension, TaskType,
                                   DataType)
from smks_core.pipe.directories import (get_item_data_directory,
                                        get_skin_data_directory)
from smks_core.pipe.file_paths import (get_incremented_file_path,
                                       get_latest_file_path_from_directory)


def should_increment(action, incremental_export):
    return action is SkinAction.EXPORT and incremental_export


def get_function_from_skin_action(skin_action: SkinAction):
    skin_functions = {SkinAction.IMPORT : import_skin_weights_from_file,
                      SkinAction.EXPORT : export_skin,
                      SkinAction.RESTORE: import_skin_weights_from_file}
    return skin_functions.get(skin_action)


def _mass_skin_action(items: list, action: SkinAction,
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

    if action not in SkinAction:
        raise RuntimeError(f'Expected a valid action from: {SkinAction}, got: '
                           f'{action}.')

    skin_data_directory = get_skin_data_directory(TaskType.RIG.value,
                                                  DataType.SKIN.value)
    LOGGER.info(f'skin_data_directory: {skin_data_directory}')

    skin_function = get_function_from_skin_action(action)

    ext = DataTypesExtension.SKIN.value
    assert isinstance(ext, str), ('Expected an extension of type str, got: '
                                  f'{ext} of type (type: {type(ext)})')

    report = MassSkinActionReport(len(items), action.value)
    for item in items:
        item_data_dir = get_item_data_directory(skin_data_directory, item)
        file_path = get_latest_file_path_from_directory(item_data_dir, ext)
        if should_increment(action, incremental_export):
            file_path = get_incremented_file_path(item_data_dir, ext)

        try:
            skin_function(item, file_path, **kwargs)
            report.add_success(item, file_path)
        except (NameError, FileNotFoundError, IndexError,
                MissingInfluencesError, FileExtensionError, Exception) as e:
            LOGGER.error(str(e))
            report.add_exception(item, file_path, message=str(e))

    report.print_final_report()


def mass_skin_import(items):
    _mass_skin_action(items, SkinAction.IMPORT)


def mass_skin_export(items):
    _mass_skin_action(items, SkinAction.EXPORT)


def mass_skin_restore(items, **kwargs):
    _mass_skin_action(items, SkinAction.RESTORE, **kwargs)
