from maya import cmds


def run_maya_script(command_string: str):
    """
    Execute given command_string as a python script using maya.cmds.
    Args:
        command_string:

    Returns:

    """
    cmds.python(command_string)
