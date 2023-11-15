from smks_core.logging import LOGGER, Indent

from smks_core.rigging import skinning

from .path_tools import get_default_file_path
from .versioning import increment_path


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

    LOGGER.info(f'items: {items}')

    callbacks = {SkinActions.IMPORT: skinning.import_skin,
                 SkinActions.EXPORT: skinning.export_skin,
                 SkinActions.RESTORE: skinning.restore_skin}
    if action not in SkinActions.VALID_ACTIONS:
        raise RuntimeError(f'Expected a valid action from: '
                           f'{SkinActions.VALID_ACTIONS}, got: {action}.')
    scene_type = 'skin'
    LOGGER.info('items:')
    successes = []
    non_treated_items = []
    for item in items:
        LOGGER.info(f'{ind.nt()}- {items}')

        LOGGER.info('Getting file_path from item...')
        file_path = get_default_file_path(scene_type, item=item)
        LOGGER.info(f'file_path: {file_path}')
        if action == SkinActions.EXPORT and incremental_export:
            LOGGER.info('incremental_export is ON. Incrementing path...')
            file_path = increment_path(file_path)
        LOGGER.info(f'file_path: {file_path}')

        result = callbacks.get(action)(item, file_path, **kwargs)
        LOGGER.info(f'result: {result}')
        if result:
            successes.append(item)
        else:
            non_treated_items.append(item)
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
