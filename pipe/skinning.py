from smks_core.logging import LOGGER, Indent

from smks_core.maya.rigging.deformers import (import_skin_weights_from_file,
                                              export_skin)
from smks_core.pipe.directories import (get_default_file_path,
                                        get_asset_data_directory, )
from smks_core.pipe.versioning import increment_path


class SkinActions:
    IMPORT = 'import'
    EXPORT = 'export'
    RESTORE = 'restore'

    VALID_ACTIONS = (IMPORT, EXPORT, RESTORE)


def mass_skin_action(items, action, incremental_export=True, **kwargs):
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

    callbacks = {SkinActions.IMPORT: import_skin_weights_from_file,
                 SkinActions.EXPORT: export_skin,
                 SkinActions.RESTORE: import_skin_weights_from_file}
    if action not in SkinActions.VALID_ACTIONS:
        raise RuntimeError(f'Expected a valid action from: '
                           f'{SkinActions.VALID_ACTIONS}, got: {action}.')
    scene_type = 'skin'
    successes = []
    non_treated_items = []
    for item in items:
        asset_data_directory = get_asset_data_directory()
        file_path = get_default_file_path(asset_data_directory, scene_type,
                                          item=item)
        if action == SkinActions.EXPORT and incremental_export:
            file_path = increment_path(file_path)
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
    mass_skin_action(items, SkinActions.IMPORT)


def mass_skin_export(items):
    mass_skin_action(items, SkinActions.EXPORT)


def mass_skin_restore(items, **kwargs):
    mass_skin_action(items, SkinActions.RESTORE, **kwargs)
