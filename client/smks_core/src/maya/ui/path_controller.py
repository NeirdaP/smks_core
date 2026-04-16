from __future__ import annotations

# Standard Libraries
import os

# Core - Logging
from smks_core.src.smks_utils.logging import LOGGER

# Core - Maya - Ui
from .maya_view_facade import MayaViewFacade
from .enums import FileMode
from .dialogs import file_dialog


class PathController:
    def __init__(self, model, view):
        super().__init__()
        self._model = model
        self._view = view

        self._maya_view = MayaViewFacade()

    @property
    def default_dirname(self):
        return os.path.dirname(self.default_file_path)

    def _update_file_path_from_default(self):
        self._view.set_file_path(str(self.default_file_path))

    def reset(self):
        """
        Restore default file path
        """
        self._update_file_path_from_default()

#  __        __          __            ___ ___       __   __   __
# |__) |  | |__) |    | /  `     |\/| |__   |  |__| /  \ |  \ /__`
# |    \__/ |__) |___ | \__,     |  | |___  |  |  | \__/ |__/ .__/
    def set_scene_type(self, scene_type):
        self._model.set_scene_type(scene_type)
        self._update_file_path_from_default()

    def browse(self, file_filter='*ma'):
        """
        Browse directory
        """
        user_choice = file_dialog(starting_directory=self.default_dirname,
                                  file_filter=file_filter,
                                  file_mode=FileMode.SINGLE_EXISTING_FILE)
        LOGGER.info(f'user_choice: {user_choice}')
        if not user_choice:
            return
        LOGGER.info(f'Setting user_file_path to: {user_choice[0]}')
        self._model.set_user_file_path(user_choice[0])
        self._view.set_file_path(str(self._model.file_path))
