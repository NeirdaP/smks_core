
# Qtpy
from qtpy.QtWidgets import QMainWindow, QWidget

# Shiboken
from shiboken2 import wrapInstance

# Maya
from maya import OpenMayaUI, cmds

from smks_core.src.smks_utils.logging import LOGGER


from .constants import NODE_EDITOR_NAME


def get_maya_main_window():
    maya_main_window_ptr = OpenMayaUI.MQtUtil.mainWindow()
    if maya_main_window_ptr is None:
        return None
    return wrapInstance(int(maya_main_window_ptr), QMainWindow)


def get_node_editor_widgets() -> list:
    # Get Maya main window
    maya_main_window = get_maya_main_window()

    # List NodeEditor panels
    child_widgets = maya_main_window.findChildren(QWidget)
    node_editor_widgets = []
    for widget in child_widgets:
        if widget.windowTitle() == NODE_EDITOR_NAME:
            print(f'Found: {widget.windowTitle()} ({widget})')
            node_editor_widgets.append(widget)
    return node_editor_widgets


def close_node_editor_windows() -> int | None:
    """
    List MainWindow's children NodeEditor widget and close them.
    Warning: Does not close docked NodeEditor Tabs.
    Returns:
        Amount of node editor windows closed, or None.
    """
    node_editor_widgets = get_node_editor_widgets()
    if not node_editor_widgets:
        LOGGER.info('No Node Editor could be found.')
        return None

    # Print the names of the NodeEditor panels
    amount = len(node_editor_widgets)
    for widget in node_editor_widgets:
        try:
            LOGGER.info(f'Closing: {widget.objectName()}...')
            widget.close()
        except RuntimeError as e:
            LOGGER.warning(str(e))
    return amount


def uv_editor():
    cmds.TextureViewWindow()
