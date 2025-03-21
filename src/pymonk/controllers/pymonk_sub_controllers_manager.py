from pathlib import Path
from typing import List, Optional

from smks_core.src.logging.report import Report
from smks_core.src.maya.ui.dialogs import FileMode
from smks_core.src.pymonk.facades.assets_facade import AssetsFacade
from smks_core.src.pymonk.maya.pymonk_maya_model import (
    PymonkMayaModel)
from smks_core.src.pymonk.controllers.pymonk_pipe_controller import (
    PymonkPipeController)

from smks_core.src.pymonk.maya.maya_limb_models.maya_limb_model import (
    MayaLimbModel)

from smks_core.src.pymonk.exceptions.builders import (
    UndeclaredPipeControllerError)


class PymonkSubControllersManager(object):
    """
    Class that regroups several controllers and uses them to organize the
    appropriate data flow between controllers.
    Controllers:
        - asset_controller
        - view_controller
        - maya_controller
        - pipe_controller
        - progress_window_controller
    """
    def __init__(self):
        super().__init__()

        self._assets_facade = AssetsFacade()
        self._maya_controller = PymonkMayaModel()
        self._pipe_controller = PymonkPipeController()

        # pipe related private attributes
        self._asset_structure_data_directory = None
        self._anim_shape_data_directory = None
        self._guide_joints_shape_data_directory = None

        self._report = Report('Auto-rig', item_type='limb')

    @property
    def pipe_controller(self):
        """
        The pipe controller needs to be declared later on by classes that
        truly requires the associated functionalities.
        Returns:

        """
        if self._pipe_controller is None:
            UndeclaredPipeControllerError('Please declare a pipe_controller '
                                          'using the set_pipe_controller '
                                          'method.')
        return self._pipe_controller

    @property
    def maya_controller(self) -> PymonkMayaModel:
        return self._maya_controller


    @property
    def assets(self):
        return self._assets_facade.assets

    @property
    def asset_names(self) -> List[str]:
        """
        Returns:
            List of all asset names.
        """
        _asset_names = [asset.name for asset in self.assets]
        return _asset_names

    #  __          __        ___          __   __   ___ ___
    # /__` | |\ | / _` |    |__      /\  /__` /__` |__   |
    # .__/ | | \| \__> |___ |___    /~~\ .__/ .__/ |___  |
    #
    @property
    def asset_name(self) -> str:
        return self.asset.name

    @property
    def root_limb_model(self) -> MayaLimbModel:
        return self.asset.root.model

    @property
    def report(self):
        return self._report

    @property
    def data_directory(self):
        if self.asset is None:
            return None
        return self.asset.data_directory

    @property
    def task_name(self):
        if self.asset is None:
            return None
        return self.asset.task_name

    @property
    def asset_structure_data_directory(self) -> Optional[Path]:
        if self._asset_structure_data_directory is None:
            path = self.pipe_controller.get_asset_structure_data_directory(
                    self.data_directory, self.task_name)
            self._asset_structure_data_directory = path
        return self._asset_structure_data_directory

    @property
    def guide_joints_shape_data_directory(self) -> Optional[Path]:
        if self._guide_joints_shape_data_directory is None:
            path = self.pipe_controller.get_guide_joints_shape_data_directory(
                    self.data_directory, self.task_name)
            self._guide_joints_shape_data_directory = path
        return self._guide_joints_shape_data_directory

    @property
    def anim_shape_data_directory(self) -> Optional[Path]:
        if self._anim_shape_data_directory is None:
            path = self.pipe_controller.get_anims_shape_data_directory(
                    self.data_directory, self.task_name)
            self._anim_shape_data_directory = path
        return self._anim_shape_data_directory

    def get_user_file_path(self, starting_directory):
        return self.maya_controller.get_user_file_path(
                FileMode.SINGLE_EXISTING_FILE, starting_directory)

    def get_guides_matrix_data_file_path(self):
        return self.pipe_controller.get_guides_matrix_data_file_path(
                self.asset.data_directory, self.asset.task_name)

    def get_anims_shape_data_file_path(self):
        return self.pipe_controller.get_anims_shape_data_file_path(
                self.asset.data_directory, self.asset.task_name)

    def message(self, message: str):
        """
        Display given message in the Maya viewport
        Args:
            message: text message to display
        """
        self.maya_controller.display_hud_message(message)


