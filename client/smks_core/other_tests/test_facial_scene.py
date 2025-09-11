import pymel.core as pm
from smks_core.src.logging.singletons import LOGGER
from smks_core.other_tests.abstract_test import AbstractTest
from smks_core.src.pipe.constants import RESULTS_SET_NAME
from smks_core.src.pipe.exceptions import (SceneTypeError, NoResultSetError,
                                           EmptyResultSetError)
from smks_core.src.pipe.kabaret.burrow.tasks import (
    retrieve_current_burrow_task)


def test_scene_name(valid_facial_scene_types=('facial', )):
    LOGGER.info('Testing scene name...')
    # Check scene name
    current_task = retrieve_current_burrow_task()
    LOGGER.info('current_task: {}'.format(current_task))

    maya_task_name = current_task.name()
    LOGGER.info('maya_task_name: {}'.format(maya_task_name))

    if maya_task_name not in valid_facial_scene_types:
        raise SceneTypeError(
            'Current scene is not of type \"facial\" scene but: \"{}\".'
            .format(maya_task_name))

    message = 'Current scene is a valid facial scene.'
    LOGGER.info(message)
    return message


def test_result_set(result_set=RESULTS_SET_NAME):
    LOGGER.info('Testing result_set...')
    if not pm.objExists(result_set):
        raise NoResultSetError(
            "No set nammed '{}' could be found."
            .format(result_set))
    LOGGER.info('{} exists.'.format(result_set))

    # Check results_set content
    set_members = pm.sets(result_set, q=True)
    if set_members:
        LOGGER.info('{} contains {} members.'.format(
            result_set, len(set_members)))
    else:
        raise EmptyResultSetError("{} is empty.".format(result_set))

    message = 'Result set is valid.'
    LOGGER.info(message)
    return message


def run():
    """Check Facial Scene."""
    try:
        test_instance = AbstractTest([test_scene_name, test_result_set])
        return test_instance.run()
    except Exception as e:
        raise e
