import os
import getpass
import logging


SPACE = ' ' * 4


def get_prefs_dir_path(user=None):
    logger = logging.getLogger('get_prefs_path')
    logger.setLevel(logging.DEBUG)

    if not user:
        user = getpass.getuser()
    logger.debug('Getting prefs_dir_path for user: {}...'.format(user))

    prefs_dir_path = os.path.join(
        'E:',
        os.path.sep,
        'system',
        'profiles',
        user,
        'AppData',
        'Local',
        'Supamonks')
    logger.debug('{}prefs_dir_path: {}'.format(
        SPACE, prefs_dir_path))
    logger.debug(
        '{}Checking if directory exists...'.format(SPACE * 2))
    dir_exists = os.path.isdir(prefs_dir_path)
    logger.debug('{}{}'.format(SPACE * 3, dir_exists))
    if not dir_exists:
        logger.info('{}Creating prefs_directory...'.format(SPACE * 2))
        os.mkdir(prefs_dir_path)
        if not os.path.isdir(prefs_dir_path):
            raise RuntimeError('Could not create directory at {}'.format(
                prefs_dir_path))
        logger.info('{}Succesfully created directory at: {}'.format(
            SPACE * 3, prefs_dir_path))
    return prefs_dir_path


def get_user_prefs(user=None):
    logger = logging.getLogger('get_user_prefs')
    logger.setLevel(logging.DEBUG)
    if not user:
        user = getpass.getuser()
    logger.debug('Getting prefs for user: {}...'.format(user))
    prefs_dir_path = get_prefs_dir_path()
    prefs_file_path = os.path.join(prefs_dir_path, 'prefs.json')

    logger.debug(
        '{}Checking if file exists...'.format(SPACE * 2))
    file_exists = os.path.isdir(prefs_file_path)
    logger.debug('{}{}'.format(SPACE * 3, file_exists))
    if not file_exists:
        logger.warning(
            '{}No prefs file could be found at: {}'.format(
                SPACE * 3, prefs_file_path))

    if not os.path.isdir(prefs_file_path):
        raise RuntimeError('prefs file does not exist.'.format(
            prefs_dir_path))
