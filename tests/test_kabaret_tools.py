import smks_core.pipe.directories
import smks_core.pipe.kabaret.burrow
import smks_core.pipe.kabaret.burrow.assets
import smks_core.pipe.kabaret.burrow.directories
import smks_core.pipe.kabaret.burrow.projects
import smks_core.pipe.kabaret.burrow.tasks
from smks_core.logging import LOGGER, Indent
from smks_core.pipe import kabaret as kbt


def run(indent=0):

    ind = Indent(indent)

    successes = []
    fails = []

    tests = [
        (smks_core.pipe.kabaret_tools.burrow.tasks.get_current_task, None),
        (smks_core.pipe.kabaret_tools.burrow.projects.get_project_from_task, smks_core.pipe.kabaret_tools.burrow.tasks.get_current_task()),
        (
            smks_core.pipe.kabaret.burrow.directories.get_project_path, smks_core.pipe.kabaret_tools.burrow.projects.get_project_from_task(
            smks_core.pipe.kabaret_tools.burrow.tasks.get_current_task())),
        (smks_core.pipe.kabaret_tools.burrow.tasks.get_task_name, smks_core.pipe.kabaret_tools.burrow.tasks.get_current_task()),
        (smks_core.pipe.kabaret_tools.burrow.tasks.get_maya_task_path, smks_core.pipe.kabaret_tools.burrow.tasks.get_current_task()),
        (kbt.get_path_basename_from_task, smks_core.pipe.kabaret_tools.burrow.tasks.get_current_task()),
        (smks_core.pipe.kabaret.burrow.tasks.get_asset_from_task, smks_core.pipe.kabaret_tools.burrow.tasks.get_current_task()),
        (smks_core.pipe.kabaret.burrow.get_asset, None),
        (kbt.get_project_from_asset, smks_core.pipe.kabaret.burrow.get_asset()),
        (kbt.get_project_name_from_asset, smks_core.pipe.kabaret.burrow.get_asset()),
        (smks_core.pipe.kabaret.burrow.assets.get_asset_name, smks_core.pipe.kabaret.burrow.get_asset()),
        (smks_core.pipe.kabaret.burrow.assets.get_asset_type, smks_core.pipe.kabaret.burrow.get_asset()),
        (kbt.get_asset_type_name, smks_core.pipe.kabaret.burrow.get_asset()),
        (kbt.get_bksn_name, smks_core.pipe.kabaret.burrow.get_asset()),
        (smks_core.pipe.kabaret.burrow.directories.get_asset_path, smks_core.pipe.kabaret.burrow.get_asset()),
        (smks_core.pipe.kabaret.burrow.directories.get_mod_path_from_asset, smks_core.pipe.kabaret.burrow.get_asset()),
        (kbt.get_facial_path_from_asset, smks_core.pipe.kabaret.burrow.get_asset()),
        (
            smks_core.pipe.kabaret.burrow.directories.get_asset_sources_directory_from_asset, smks_core.pipe.kabaret.burrow.get_asset()),
        (
            smks_core.pipe.kabaret.burrow.directories.get_asset_sources_directory_from_task, smks_core.pipe.kabaret_tools.burrow.tasks.get_current_task()),
    ]
    for runned, (test, arg) in enumerate(tests):
        try:
            LOGGER.info('Testing {}() ...'.format(test.__name__))

            result = test() if arg is None else test(arg)
            LOGGER.info('{}returned: {}'.format(ind.nt(1), result))
            successes.append([test.__name__, result])
        except Exception as e:
            fails.append([test.__name__, str(e)])
            LOGGER.error('{}!! {} !!'.format(ind.nt(1), e))

    LOGGER.info('')
    LOGGER.info(
        'kabaret_tools_tests Ended with {} successes and {} fails out of {} '
        'runned tests.'.format(successes, len(fails), runned))

    if successes:
        LOGGER.info('')
        LOGGER.info('Following Functions succeeded:')
        for success in successes:
            LOGGER.info('{}{} returned {}'.format(ind.nt(1), *success))
    if fails:
        LOGGER.info('')
        LOGGER.error('Following Functions failed:')
        for fail in fails:
            LOGGER.error('{}{} raised {}'.format(ind.nt(1), *fail))
