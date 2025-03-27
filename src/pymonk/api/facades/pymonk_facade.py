from pathlib import Path
from typing import List, Optional

from smks_core.src.logging.report import Report
from smks_core.src.maya.facades.maya_view_facade import MayaViewFacade
from smks_core.src.maya.ui.dialogs import FileMode
from smks_core.src.pymonk.api.facades.assets_facade import AssetsFacade
from smks_core.src.pymonk.core.directories import (
    get_asset_structure_data_directory, get_guide_joints_shape_data_directory,
    get_anims_shape_data_directory, get_guides_matrix_data_file_path,
    get_anims_shape_data_file_path)
from smks_core.src.pymonk.core.maya.pymonk_maya_facade import PymonkMayaFacade
from smks_core.src.pymonk.api.facades.pymonk_pipe_facade import (
    PymonkPipeFacade)

from smks_core.src.pymonk.core.maya.maya_limb_models.maya_limb_model import (
    MayaLimbModel)

from smks_core.src.pymonk.core.exceptions.builders import (
    UndeclaredPipeControllerError)
from supa.lib.py_tools.features.pymonk.models.pymonk_pipe_model import (
    PymonkPipeModel)


class PymonkFacade:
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
    _instance = None  # Singleton instance

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._model = PymonkPipeModel()
            cls._assets_facade = AssetsFacade()
            cls._maya_view = MayaViewFacade()
            cls._maya_facade = PymonkMayaFacade()
            cls._pipe_facade = PymonkPipeFacade()
            cls._report = Report('Auto-rig', item_type='limb')
        return cls._instance

    def __init__(self):
        if not hasattr(self, "_initialized"):  # Prevent re-initialization
            self._initialized = True  # Flag to prevent re-init

    @property
    def model(self):
        return self._model

    @property
    def pipe_facade(self):
        """
        The pipe controller needs to be declared later on by classes that
        truly requires the associated functionalities.
        Returns:

        """
        if self._pipe_facade is None:
            UndeclaredPipeControllerError('Please declare a pipe_controller '
                                          'using the set_pipe_controller '
                                          'method.')
        return self._pipe_facade

    @property
    def maya_facade(self):
        return self._maya_facade

    @property
    def assets(self):
        return self._assets_facade.assets

    @property
    def asset(self):
        return self._assets_facade.asset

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
        if self.model.asset_structure_data_directory is None:
            path = get_asset_structure_data_directory(self.data_directory,
                                                      self.task_name)
            self.model.asset_structure_data_directory = path
        return self.model.asset_structure_data_directory

    @property
    def guide_joints_shape_data_directory(self) -> Optional[Path]:
        if self.model.guide_joints_shape_data_directory is None:
            path = get_guide_joints_shape_data_directory(self.data_directory,
                                                         self.task_name)
            self.model.guide_joints_shape_data_directory = path
        return self.model.guide_joints_shape_data_directory

    @property
    def anim_shape_data_directory(self) -> Optional[Path]:
        if self.model.anim_shape_data_directory is None:
            path = get_anims_shape_data_directory(self.data_directory,
                                                  self.task_name)
            self.model.anim_shape_data_directory = path
        return self.model.anim_shape_data_directory

    def get_user_file_path(self, starting_directory):
        return self._maya_view.get_user_file_path(
                FileMode.SINGLE_EXISTING_FILE, starting_directory)

    def get_guides_matrix_data_file_path(self):
        return get_guides_matrix_data_file_path(self.asset.data_directory,
                                                self.asset.task_name)

    def get_anims_shape_data_file_path(self):
        return get_anims_shape_data_file_path(self.asset.data_directory,
                                              self.asset.task_name)
