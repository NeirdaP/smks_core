from pathlib import Path
from typing import Union

from maya import cmds

from smks_core.src.logging.singletons import LOGGER
from smks_core.src.maya.ui.messages import display_hud_message
from smks_core.src.maya.ui.dialogs import file_dialog
from smks_core.src.maya.ui.enums import FileMode
from smks_core.src.maya.ui.panels import close_node_editor_windows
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
