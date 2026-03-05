from maya import cmds

from smks_core.src.maya.core.nodes.utils import set_item_display_type
from smks_core.src.maya.decorators import undoable

from smks_core.src.smks_utils.logging import LOGGER, SPACE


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


@undoable
def set_items_display_type(items, value=0, ignore_disabled=True, force=False,
                           ignore_connected=False):
    """Set given items' display type to new_value."""
    for item in items:
        LOGGER.debug(f'{SPACE}- {item}')
        shapes = cmds.listRelatives(item, shapes=True, fullPath=True)
        if shapes:
            for shape in shapes:
                LOGGER.debug(f'{SPACE * 2}- {shape}')
                set_item_display_type(
                    shape, value,
                    ignore_disabled=ignore_disabled,
                    force=force, ignore_connected=ignore_connected)
        else:
            set_item_display_type(
                item, value,
                ignore_disabled=ignore_disabled,
                force=force, ignore_connected=ignore_connected)


def get_maya_version() -> int:
    return int(cmds.about(version=True).split(' ', 1)[0])
