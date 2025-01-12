from smks_core.logging import LOGGER
from smks_core.maya.ui.dialogs import get_user_text_input


def get_project_name():
    try:
        from smks_core.pipe.kabaret.burrow.tasks.get import (
            get_current_burrow_task)
        from smks_core.pipe.kabaret.burrow.projects import (
            get_burrow_project_from_task, get_burrow_project_name)
        current_task = get_current_burrow_task()
        project = get_burrow_project_from_task(current_task)
        return get_burrow_project_name(project)
    except Exception as e:
        LOGGER.error(str(e))
        LOGGER.warning('Unable to get project name from '
                       'smks_core.pipe.kabaret.burrow package. '
                       'Getting user input')

        user_defined_project_name = get_user_text_input('project name')
        LOGGER.info(f'user_defined_project_name: {user_defined_project_name}')
        return user_defined_project_name

def get_task_name():
    try:
        from smks_core.pipe.kabaret.burrow.tasks.get import (
            get_burrow_task_name, get_current_burrow_task)
        current_task = get_current_burrow_task()
        return get_burrow_task_name(current_task)
    except Exception as e:
        LOGGER.error(str(e))
        LOGGER.warning('Unable to get task name from '
                       'smks_core.pipe.kabaret.burrow package. '
                       'Getting user input')

        user_defined_task_name = get_user_text_input('task name')
        LOGGER.info(f'user_defined_task_name: {user_defined_task_name}')
        return user_defined_task_name
