# Maya
from pathlib import Path

from maya import cmds

# Core - Utils
from smks_core.src.smks_utils.python.functions import (
    get_nice_name_from_function)

# Local Relative Imports
from .panels import get_maya_main_window_name


def create_custom_menu(menu_name: str, commands: list[callable],
                       icons: dict | None=None):
    """
    Create a custom Maya menu with (label, function) pairs.
    # Example usage:
    ```
    def say_hello():
        print("Hello from Maya!")

    def select_geometry():
        cmds.select(cmds.ls(geometry=True))

    create_custom_menu([
        ("Print Hello", say_hello),
        ("Select Geometry", select_geometry),
    ])
    ```
    """
    if not menu_name:
        raise ValueError(f'Expected a menu name, got: {menu_name}.')

    maya_window = get_maya_main_window_name()

    # Remove existing menu if present
    if cmds.menu(menu_name, exists=True):
        cmds.deleteUI(menu_name)

    # Create the menu
    custom_menu = cmds.menu(menu_name, label=menu_name, parent=maya_window,
                            tearOff=True)

    # Add each command as a menu item
    for i, func in enumerate(commands):
        kwargs = {"parent" : custom_menu,
                  "label"  : get_nice_name_from_function(func),
                  "command": lambda *_, f=func: f()}
        if icons:
            kwargs["image"] = icons.get(func, "")

        print(f"cmds.menuItem(**{kwargs})")

        # kwargs.pop("image")
        cmds.menuItem(**kwargs)
