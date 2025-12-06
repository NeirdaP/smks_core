from maya import cmds


def get_maya_workspace_project_path() -> str:
    project_path = cmds.workspace(q=True, rd=True)
    print(f'{project_path=}')
    return project_path
