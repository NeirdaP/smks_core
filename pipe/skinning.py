import logging
from . import path_tools
from smks_core.rigging import skinning


SPACE = ' ' * 4


def mass_skin_action(items, action):
    """
    mass skin export function
    """
    if not items:
        raise RuntimeError('Please provide items.')

    logging.info('items: {}'.format(items))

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
    logging.info('items:')
    for item in items:
        logging.info('{}- {}'.format(SPACE, items))

        logging.info('Getting file_path from item...')
        file_path = path_tools.get_default_file_path(scene_type, item=item)
        logging.info('file_path: {}'.format(file_path))

        callbacks.get(action)(item, file_path)


def mass_skin_import(items):
    mass_skin_action(items, 'import')


def mass_skin_export(items):
    mass_skin_action(items, 'export')


def mass_skin_restore(items):
    mass_skin_action(items, 'restore')
