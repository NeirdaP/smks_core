from __future__ import annotations

# Standard Libraries
from pathlib import Path

# Maya
from maya import cmds

# Core
from smks_core.src.exceptions import UserPathError

# Core - Utils
from smks_core.src.smks_utils.linguistics import plural

# Core - Maya
from smks_core.src.maya.core.nodes.selection_utils import (
    activate_selection_order_tracking)
from smks_core.src.maya.core.nodes.dg.deformers.utils import (
    add_geometries_to_deformer)

# Core - Qt
from smks_core.src.qt.dialogs.confirm_dialog import RoundedConfirmDialog

# Local Relative Imports
from .constants import CHANNEL_BOX_LAYER_EDITOR
from .dialogs import file_dialog
from .enums import FileMode, SelectType
from .messages import display_hud_message


def prompt_user_and_add_geometries_to_wire(geometries: list[str], wire: str):
    plr = plural(geometries, singular_noun='geometry')
    label = f'geometr{plr}'
    dialog = RoundedConfirmDialog(f'Do you want to add {len(geometries)} {label} to '
                           f'the {wire} deformer?')
    if dialog.exec_():
        add_geometries_to_deformer(geometries, wire)


def activate_selection_order_tracking_and_display_message(
        message: str='Now Tracking The Selection Order...'):
    """Activate Selection Order Tracking."""
    activate_selection_order_tracking()
    display_hud_message(message)


ENUM_TO_MAYA_SELECT_TYPE = {
    SelectType.ALL: "allObjects",
    SelectType.NONE: "allObjects",
    SelectType.HANDLE: "handle",
    SelectType.JOINT: "joint",
    SelectType.CURVE: "curve",
    SelectType.SURFACE: "surface",
    SelectType.NURBS_SURFACES: "nurbsSurface",
    SelectType.POLY_SURFACES: "polymesh",
    SelectType.DEFORMERS: "deformer",
    SelectType.DYNAMIC: "dynamic",
    SelectType.RENDERING: "rendering",
    SelectType.MISCELLANEOUS: "miscellaneous",
}


def set_select_type(select_type: SelectType):
    kwargs = {}
    if select_type is SelectType.ALL:
        kwargs["allObjects"] = True
    elif select_type is SelectType.NONE:
        kwargs["allObjects"] = False
    else:
        key = ENUM_TO_MAYA_SELECT_TYPE[select_type]
        kwargs[key] = True
    print(f"{kwargs=}")
    cmds.selectType(**kwargs)


def get_existing_file_path_from_user(
        starting_directory: str | Path=None) -> Path | None:
    """
    Args:
        starting_directory:

    Returns:
        Single existing Path instance.

    Raises:
        UserPathError: if returned path is None.
    """
    user_file_path = file_dialog(file_mode=FileMode.SINGLE_EXISTING_FILE,
                                 file_filter=None,
                                 starting_directory=starting_directory)
    return user_file_path


def get_any_file_path_from_user(starting_directory: str | Path=None) -> Path:
    """
    Args:
        starting_directory:

    Returns:
        An already existing or not yet existing user defined file path.
    """
    return file_dialog(FileMode.ANY_FILE, starting_directory)


def get_user_text_input(label: str='text'):
    """
    Open a promptDialog to get a text input from user.
    Args:
        label:

    Returns:
        string output
    """
    class Button:
        OK = 'OK'
        CANCEL = 'Cancel'

    title = label.capitalize()
    message = f'Please enter a {label}:'
    result = cmds.promptDialog(title=title,
                               message=message,
                               button=[Button.OK, Button.CANCEL],
                               defaultButton=Button.OK,
                               cancelButton=Button.CANCEL,
                               dismissString=Button.CANCEL)

    if result == Button.OK:
        user_input = cmds.promptDialog(query=True, text=True)
        return user_input
    else:
        return None


def get_channel_box_workspace_control():
    if cmds.workspaceControl(CHANNEL_BOX_LAYER_EDITOR, exists=True):
        return CHANNEL_BOX_LAYER_EDITOR
    return None


def tab_workspace(workspace_control: str):
    print("\nTabbing workspace control...")
    from maya import cmds
    try:
        if cmds.workspaceControl(workspace_control, exists=True):
            # Find the Channel Box workspace control
            channel_box_layer_editor = get_channel_box_workspace_control()
            if channel_box_layer_editor:
                # Tab SupaTools into the Channel Box tabs
                cmds.workspaceControl(
                        workspace_control, e=True,
                        tabToControl=(channel_box_layer_editor, -1))
                print(f"[+] Successfully tabbed '{workspace_control}' into "
                      f"'{channel_box_layer_editor}'.")
            else:
                # Fallback: dock to main window if channel box doesn't exist
                default_dock_space = "left"
                cmds.workspaceControl(workspace_control, e=True,
                                      dockToMainWindow=(default_dock_space, 1))
                print(f"[+] Docked '{workspace_control}' to main window "
                      f"'{default_dock_space}'.")
    except Exception as e:
        print(f"[!] Deferred tabbing failed: {e}.")


def toggle_manip_tool(mode='Move'):
    """
    Toggles given manip tool mode to change following this order:
    Object, Local, World in Move mode
    and Object, Local, Gimbal in Rotate mode
    Default mode is 'Move'
    """
    cmd_dict = {'Move': (cmds.manipMoveContext, ('Objet', 'Local', 'World')),
                'Rotate': (cmds.manipRotateContext, ('Objet', 'World', 'Gimbal'))}
    manip_command, modes = cmd_dict.get(mode)
    val = manip_command(mode, q=True, mode=True)
    val = 0 if val == 2 else val + 1
    display_hud_message(f'{mode} { modes[val]}')
    manip_command(mode, e=True, mode=val)
