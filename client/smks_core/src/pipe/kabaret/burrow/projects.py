from smks_core.src.pipe.kabaret.common import KabaretProject, KabaretTask


def identify_kabaret_project_from_task(task: KabaretTask) -> KabaretProject:
    """
     Wrapper function for smks_studio.burrow.task.Task's root().project()
     method.
    Args:
        task (burrow.Task): smks_studio.burrow.task.Task instance

    Returns (burrow.Project): smks_studio.burrow.project.Project instance
    """
    return task.root().project()


def get_burrow_project_name(project: KabaretProject) -> str:
    """
    Wrapper function for smks_studio.burrow.project.Project's name() method.
    Args:
        project (burrow.Project): smks_studio.burrow.project.Project instance

    Returns (str): burrow project name string
    """
    return project.name()
