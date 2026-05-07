from maya import cmds

# Core - Utils
from smks_core.src.smks_utils.logging import LOGGER, SPACE

from .decorators import undoable
from ...pipe import CLEAN_BACKUP_GRP
from ...pymel.core.nodes.dg.utils import assign_shader

# Local Imports
from .file_utils import export_item
from .nodes.utils import set_item_display_type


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


@undoable
def clean_item(item: str, obj_export=True, backup_grp_name=CLEAN_BACKUP_GRP):
    """
    Clean given item by exporting it as an obj file, re-importing it and
    re-applying its shaders.
    """
    cmds.makeIdentity(item, apply=True, t=True, r=True, s=True, n=False,
                     pn=True)
    cmds.delete(item, ch=True)

    items = cmds.ls(item, long=False)
    if not items:
        raise RuntimeError(f'No item named "{item}" exists in the scene.')
    if len(items) > 1:
        raise RuntimeError(f'More than 1 item is named "{item}" in the scene.')

    # get shader
    assigned_shaders = []
    for shape in item.getShapes():
        shaders = get_assigned_shaders(shape)
        if shaders:
            assigned_shaders.extend(shaders)
    LOGGER.info(f'assigned_shaders: {assigned_shaders}')

    assigned_shaders = list(set(assigned_shaders))

    assigned_shader = None
    if assigned_shaders:
        if len(assigned_shaders) > 1:
            raise RuntimeError(f'More than one ({len(assigned_shaders)}) '
                               f'shaders are connected to item : {item}.')
        assigned_shader = assigned_shaders[0]
    # Store item_nice name, getting rid of Maya invalid caracters
    if obj_export:
        export_item(item, backup_grp_name)

    if assigned_shader:
        # shader_type = assigned_shader.type()  # Pymel
        shader_type = cmds.objectType(assigned_shader)
        assign_shader([item], shader_type, assigned_shader, use_existing=True)
