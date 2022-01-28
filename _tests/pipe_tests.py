from smks_core.logging import LOGGER, Indent
from smks_core.pipe import kabaret_tools as kbt


def kabaret_tools_tests(indent=0):

    ind = Indent(indent)

    successes = []
    fails = []

    tests = [
        (kbt.get_current_task, None),
        (kbt.get_project_from_task, kbt.get_current_task()),
        (kbt.get_project_path, kbt.get_project_from_task(
            kbt.get_current_task())),
        (kbt.get_maya_task_name, kbt.get_current_task()),
        (kbt.get_maya_task_path, kbt.get_current_task()),
        (kbt.get_path_basename_from_task, kbt.get_current_task()),
        (kbt.get_asset_from_task, kbt.get_current_task()),
        (kbt.get_asset, None),
        (kbt.get_project_from_asset, kbt.get_asset()),
        (kbt.get_project_mame_from_asset, kbt.get_asset()),
        (kbt.get_asset_name, kbt.get_asset()),
        (kbt.get_asset_type, kbt.get_asset()),
        (kbt.get_asset_type_name, kbt.get_asset()),
        (kbt.compute_vray_attr_value, kbt.get_asset()),
        (kbt.get_bksn_name, kbt.get_asset()),
        (kbt.get_static_bksn_name, kbt.get_asset()),
        (kbt.get_asset_path, kbt.get_asset()),
        (kbt.get_mod_path_from_asset, kbt.get_asset()),
        (kbt.get_facial_path_from_asset, kbt.get_asset()),
        (kbt.get_asset_sources_path_from_asset, kbt.get_asset()),
        (kbt.get_asset_sources_path_from_task, kbt.get_current_task()),
        (kbt.get_asset_skin_export_path_from_task, kbt.get_current_task()),

    ]
    for runned, (test, arg) in enumerate(tests):
        try:
            LOGGER.info('Testing {}() ...'.format(test.func_name))

            result = test() if arg is None else test(arg)
            LOGGER.info('{}returned: {}'.format(ind.nt(1), result))
            successes.append([test.func_name, result])
        except Exception as e:
            fails.append([test.func_name, str(e)])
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
