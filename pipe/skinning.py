from smks_core.logging import LOGGER, Indent

from smks_core.maya.deformers.skin_clusters.tools import (export_skin,
                                                          import_skin_weights_from_file)
from smks_core.pipe.config import (SkinActions, DataTypesExtensions, TaskTypes,
                                   DataTypes, )
from smks_core.pipe.directories import (get_asset_data_directory,
                                        _get_typed_data_directory,
                                        get_item_data_directory, )
from smks_core.pipe.file_paths import (get_incremented_file_path,
                                       get_latest_file_path_from_directory, )

def should_increment(action, incremental_export):
    return action == SkinActions.EXPORT and incremental_export


def _mass_skin_action(items, action, incremental_export=True, **kwargs):
    """
    mass skin action function
    :param items: list of items
    :type items: list, tuple
    :param action: action type
    :type action: str
    :param incremental_export:
    :type incremental_export: bool
    :param kwargs: optional keyword arguments
    :type kwargs: dict
    :raises:
        RuntimeError: if items argument is empty.
        RuntimeError: if action is not valid.
    """
    ind = Indent(0)
    if not items:
        raise RuntimeError('Please provide items.')

    callbacks = {
        SkinActions.IMPORT: import_skin_weights_from_file,
        SkinActions.EXPORT: export_skin,
        SkinActions.RESTORE: import_skin_weights_from_file}
    if action not in SkinActions.VALID_ACTIONS:
        raise RuntimeError(f'Expected a valid action from: '
                           f'{SkinActions.VALID_ACTIONS}, got: {action}.')

    task_name = TaskTypes.RIG
    data_type = DataTypes.SKIN
    ext = DataTypesExtensions.SKIN

    asset_data_directory = get_asset_data_directory()
    skin_data_directory = _get_typed_data_directory(asset_data_directory,
                                                    task_name, data_type)

    successes = []
    non_treated_items = []
    for item in items:
        item_data_dir = get_item_data_directory(skin_data_directory, item)
        file_path = get_latest_file_path_from_directory(item_data_dir, ext)
        if should_increment(action, incremental_export):
            file_path = get_incremented_file_path(item_data_dir, ext)

        try:
            result = callbacks.get(action)(item, file_path, **kwargs)
        except (NameError, FileNotFoundError) as e:
            LOGGER.error(str(e))
            result = False

        if result:
            successes.append(item)
        else:
            non_treated_items.append(item)

    if non_treated_items:
        LOGGER.info('non_treated_items:')
        for _ in non_treated_items:
            LOGGER.info(f'{ind.nt()}- {_}')
    action_name = action[:-1] if action.endswith('e') else action
    LOGGER.info(f'Successfully {action_name}ed {len(successes)}/{len(items)} '
                f'items. See script editor for more details')


def mass_skin_import(items):
    _mass_skin_action(items, SkinActions.IMPORT)


def mass_skin_export(items):
    _mass_skin_action(items, SkinActions.EXPORT)


def mass_skin_restore(items, **kwargs):
    _mass_skin_action(items, SkinActions.RESTORE, **kwargs)
