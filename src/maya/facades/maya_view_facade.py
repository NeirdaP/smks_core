from pathlib import Path
from typing import Union

from maya import cmds

from smks_core.src.logging import LOGGER
from smks_core.src.maya.display import display_hud_message, focus
from smks_core.src.maya.ui.dialogs import FileMode, file_dialog
from smks_core.src.maya.ui.maya_panels import close_node_editors_windows
from smks_core.src.python.object_types import check_type


class MayaViewFacade:
    """
    Class that facilitates Maya view actions such as:
    - displaying Viewport messages
    - fitting viewport to content
    - calling the fileDialog to ask user for a path
    - call the UVEditor dialog
    """
    _instance = None  # Singleton instance

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        if not hasattr(self, "_initialized"):  # Prevent re-initialization
            self._initialized = True  # Flag to prevent re-init

    # region Static Methods
    @staticmethod
    def view_fit(items):
        focus(items)

    @staticmethod
    def display_hud_message(message):
        """
        Display given message in the Maya viewport
        Args:
            message:

        Returns:

        """
        LOGGER.info(message)
        print(message)
        display_hud_message(message)

    @staticmethod
    def file_dialog(starting_directory, file_filter, file_mode):
        return cmds.fileDialog2(startingDirectory=starting_directory,
                                fileFilter=file_filter, fileMode=file_mode)

    @staticmethod
    def get_user_file_path(file_mode: FileMode=FileMode.ANY_FILE,
                           starting_directory: Union[str, Path]=None) -> Path:
        """
        Open a maya file dialog to get a file path from user.
        Args:
            file_mode: True for load/open mode, False for write/save mode.
            starting_directory: starting directory when opening dialog.

        Returns:
            Single file path
        """
        file_path = file_dialog(file_mode=file_mode,
                                starting_directory=str(starting_directory))
        check_type(file_path, str, 'file_path')
        return Path(file_path)

    @staticmethod
    def uv_editor():
        cmds.TextureViewWindow()

    @staticmethod
    def close_node_editor():
        close_node_editors_windows()
    # endregion

    # region Public Method
    def message(self, message: str):
        """
        Display given message in the Maya viewport
        Args:
            message: text message to display
        """
        self.display_hud_message(message)
    # endregion
