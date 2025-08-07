from smks_core.src.logging.indent import Indent
from smks_core.src.logging.singletons import LOGGER
from smks_core.src.pipe.kabaret.burrow.assets import (get_asset,
                                                      get_asset_name,
                                                      get_asset_type,
                                                      get_asset_type_name,
                                                      get_facial_path_from_asset)
from smks_core.src.pipe.kabaret.burrow.directories import (get_project_path,
                                                           get_asset_path,
                                                           get_mod_path_from_asset,
                                                           get_asset_sources_directory_from_asset,
                                                           get_asset_sources_directory_from_task)
from smks_core.src.pipe.kabaret.burrow.projects import (
    get_burrow_project_from_task)
from smks_core.src.pipe.kabaret.burrow.tasks.get import (
    get_current_burrow_task, get_burrow_task_name, get_maya_task_path,
    get_path_basename_from_task, get_asset_from_task)


def run(indent=0):

    ind = Indent(indent)

    successes = []
    fails = []

    tests = [(get_current_burrow_task, None),
             (get_burrow_project_from_task, get_current_burrow_task()),
             (get_project_path, get_burrow_project_from_task(get_current_burrow_task())),
             (get_burrow_task_name, get_current_burrow_task()),
             (get_maya_task_path, get_current_burrow_task()),
             (get_path_basename_from_task, get_current_burrow_task()),
             (get_asset_from_task, get_current_burrow_task()),
             (get_asset, None),
             (get_asset_name, get_asset()),
             (get_asset_type, get_asset()),
             (get_asset_type_name, get_asset()),
             (get_asset_path, get_asset()),
             (get_mod_path_from_asset, get_asset()),
             (get_facial_path_from_asset, get_asset()),
             (get_asset_sources_directory_from_asset, get_asset()),
             (get_asset_sources_directory_from_task, get_current_burrow_task())]
    ran = 0
    for ran, (test, arg) in enumerate(tests):
        try:
            LOGGER.info(f'Testing {test.__name__}() ...')
            result = test() if arg is None else test(arg)
            LOGGER.info(f'{ind.nt(1)}returned: {result}')
            successes.append([test.__name__, result])
        except Exception as e:
            fails.append([test.__name__, str(e)])
            LOGGER.error(f'{ind.nt(1)}!! {e} !!')

    LOGGER.info('')
    LOGGER.info(f'kabaret_tools_tests Ended with {successes} successes and '
                f'{len(fails)} fails out of {ran} ran tests.')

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
