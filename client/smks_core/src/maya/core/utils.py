from maya import cmds

from smks_core.src.smks_utils.logging import LOGGER


def run_maya_script(command_string: str):
    """
    Execute given command_string as a python script using maya.cmds.
    Args:
        command_string:
    """
    LOGGER.info('Running script...')
    LOGGER.info("# Start #")
    print(command_string)
    LOGGER.info('# End #')
    cmds.python(command_string)
