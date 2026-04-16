from __future__ import annotations

from maya import cmds

from smks_core.src.smks_utils.colors import Color
from smks_core.src.smks_utils.logging import LOGGER

from smks_core.src.maya.core.decorators import ignore_selection
from smks_core.src.maya.core.nodes.naming.exceptions import HomonymsError

# Local Relative Imports
from .enums import MayaDgType


@ignore_selection
def ensure_display_layer_exists(name: str,
                                content: None | str | list[str]) -> str:
    """

    Args:
        content: node name or list of node names to add as members to the
        display layer.
        name: name of the display layer

    Returns:
        The display layer name.

    Raises:
        NameError: If name is already used by anything else than a display
        layer.

    """
    if isinstance(content, str):
        content = [content]

    if cmds.ls(name, type=MayaDgType.DISPLAY_LAYER.value):
        cmds.editDisplayLayerMembers(name, content, noRecurse=True)
        return name

    if cmds.objExists(name):
        homonym_type = cmds.objectType(name)
        raise NameError(f'A node named {name} of {homonym_type} type '
                        f'already exist in the scene. Please rename it '
                        f'first or use a different name.')

    if content:
        display_layer = cmds.createDisplayLayer(content, name=name,
                                                noRecurse=True)
    else:
        display_layer = cmds.createDisplayLayer(name=name, noRecurse=True)
    LOGGER.info(f'Created display layer: {display_layer}')
    return display_layer


def set_display_layer_color(name: str, color: Color):
    """
    Returns:
    """
    if not name:
        raise NameError(f'Expected a displayLayer name, got: {name}.')

    display_layers = cmds.ls(name, type=MayaDgType.DISPLAY_LAYER.value)
    if not display_layers:
        raise NameError(f"Expected an existing display layer named: {name}, "
                        f"got: {display_layers}")
    if len(display_layers) > 1:
        raise HomonymsError(f"Expected only one display_layer named: {name}, "
                            f"got: {display_layers}")

    settings = {"overrideRGBColors": True,
                "overrideColorRGB": color.as_float,
                # "displayType": 0,
                # "color": 5,
                # "overrideColorA": 1
                }
    for attr_name, value in settings.items():
        if isinstance(value, (tuple, list)):
            cmds.setAttr(f"{name}.{attr_name}", *value)
        else:
            cmds.setAttr(f"{name}.{attr_name}", value)
