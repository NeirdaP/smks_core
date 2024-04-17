def get_project_from_task(task):
    if not task:
        return None
    return task.root().project()


def get_project_name(project):
    return project.name()
