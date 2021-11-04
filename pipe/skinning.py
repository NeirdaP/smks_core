from smks_core.utils.python import logging_tools
from . import path_tools
from smks_core.rigging import skinning


SPACE = ' ' * 4


def mass_skin_action(items, action):
    """
    mass skin export function
    """
    if not items:
        raise RuntimeError('Please provide items.')

    LOGGER.info('items: {}'.format(items))

    callbacks = {
        'import': skinning.import_skin,
        'export': skinning.export_skin,
        'restore': skinning.restore_skin,
    }
    if action not in callbacks.keys():
        raise RuntimeError(
            'Expected a valid action {}. Got: {}.'.format(
                callbacks.keys(), action))

    scene_type = 'skin'
    LOGGER.info('items:')
    successes = []
    non_treated_items = []
    for item in items:
        LOGGER.info('{}- {}'.format(SPACE, items))

        LOGGER.info('Getting file_path from item...')
        file_path = path_tools.get_default_file_path(scene_type, item=item)
        LOGGER.info('file_path: {}'.format(file_path))

        result = callbacks.get(action)(item, file_path)
        LOGGER.info('result: {}'.format(result))
        if result:
            successes.append(item)
        else:
            non_treated_items.append(item)
    LOGGER.info('non_treated_items:')
    for _ in non_treated_items:
        LOGGER.info('{}- {}'.format(SPACE, _))
    action_name = action[:-1] if action.endswith('e') else action
    LOGGER.info(
        'Successfully {}ed {}/{} items. See script editor for more details'
        .format(action_name, len(successes), len(items)))


def mass_skin_import(items):
    mass_skin_action(items, 'import')


def mass_skin_export(items):
    mass_skin_action(items, 'export')


def mass_skin_restore(items):
    mass_skin_action(items, 'restore')
