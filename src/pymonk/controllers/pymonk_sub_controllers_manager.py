from pathlib import Path
from typing import Union, List, Optional

import pymel.core as pm
from pymel.core.nodetypes import Transform, Joint

from smks_core.src.logging import LOGGER
from smks_core.src.logging.report import Report
from smks_core.src.maya.ui.dialogs import FileMode
from smks_core.src.pymonk.api.limb_models import get_root_limb_models
from smks_core.src.pymonk.controllers.pymonk_maya_controller import (
    PymonkMayaController)
from smks_core.src.pymonk.controllers.pymonk_pipe_controller import (
    PymonkPipeController)
from smks_core.src.pymonk.maya.maya_limb_models.maya_limb_model_updater import (
    MayaLimbModelUpdater)
from smks_core.src.pymonk.maya.maya_limb_models.maya_limb_model import (
    MayaLimbModel)
from smks_core.src.pymonk.maya.maya_limb_models.get import get_limb_models
from smks_core.src.pymonk.asset import Asset
from smks_core.src.pymonk.maya.maya_assets.maya_asset_tools import (
    get_maya_asset_from_root_limb_model)

from smks_core.src.pymonk.exceptions.builders import UndeclaredPipeControllerError
from smks_core.src.pymonk.exceptions.limbs.root import MultipleRootsError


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
        self._root_limb_models = []
        self._assets = []
        self._maya_controller = PymonkMayaController()
        self._pipe_controller = PymonkPipeController()

        # pipe related private attributes
        self._asset_structure_data_directory = None
        self._anim_shape_data_directory = None
        self._guide_joints_shape_data_directory = None

        self._report = Report('Auto-rig', item_type='limb')

    @property
    def asset_controller(self):
        return self._asset_controller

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
    def maya_controller(self) -> PymonkMayaController:
        return self._maya_controller

    @property
    def selected_fk_anims(self):
        return self.maya_controller.selected_controllers

    @property
    def ignore_referenced_roots(self):
        return True

    @property
    def root_limb_models(self) -> List[MayaLimbModel]:
        """
        Store limb_models in a class attribute.
        Returns:

        """
        if not self._root_limb_models:
            _root_limb_models = get_root_limb_models(
                    ignore_referenced=self.ignore_referenced_roots)
            self._remove_ghost_root_limb_models()
            for root_limb_model in _root_limb_models:
                if root_limb_model not in self._root_limb_models:
                    self._root_limb_models.append(root_limb_model)
        return self._root_limb_models

    @property
    def assets(self) -> List[Asset]:
        """
        Return all the scenes assets, based on existing LimbModels of type
        root.
        Returns:
            list of Asset instances for each root LimbModel in the scene.
        """
        root_limb_models = self.root_limb_models
        if not root_limb_models:
            self._assets = []
        else:
            stored_limb_models = [asset.root.model for asset in self._assets]
            for asset in self._assets:
                if asset.root.model not in root_limb_models:
                    self._assets.remove(asset)
            for root_limb_model in root_limb_models:
                if root_limb_model not in stored_limb_models:
                    asset = get_maya_asset_from_root_limb_model(
                            root_limb_model)
                    if asset:
                        self._assets.append(asset)
        return self._assets

    @property
    def asset_names(self) -> List[str]:
        """
        Returns:
            List of all asset names.
        """
        _asset_names = [asset.name for asset in self.assets]
        return _asset_names

    @property
    def asset_namespaces(self) -> List[str]:
        """
        Returns:
            List of all asset namespaces.
        """
        _asset_namespaces = [limb_model.namespace()
                             for limb_model in self.root_limb_models]
        return _asset_namespaces

    #  __          __        ___          __   __   ___ ___
    # /__` | |\ | / _` |    |__      /\  /__` /__` |__   |
    # .__/ | | \| \__> |___ |___    /~~\ .__/ .__/ |___  |
    #
    @property
    def asset_name(self) -> str:
        return self.asset.name

    @property
    def asset(self) -> Optional[Asset]:
        """
        Returns:
            Single MayaAsset instance in the scene if any, or None.
        Raises:
            MultipleRootsError: if more than one asset
        """
        assets = self.assets
        if not assets:
            return None
        amount = len(assets)
        if amount > 1:
            raise MultipleRootsError(f'Expected only one root, got: {amount}.')
        asset = assets[0]
        return asset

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

    def get_item_color(self, item: Union[Transform, Joint]) -> str:
        """
        Get the color name based on the shape's overrideColor of given item.
        Args:
            item: transform node.

        Returns:
            Color name
        """
        return self.maya_controller.get_item_color(item)

    def get_guides_matrix_data_file_path(self):
        return self.pipe_controller.get_guides_matrix_data_file_path(
                self.asset.data_directory, self.asset.task_name)

    def get_anims_shape_data_file_path(self):
        return self.pipe_controller.get_anims_shape_data_file_path(
                self.asset.data_directory, self.asset.task_name)

    def _remove_ghost_root_limb_models(self):
        """
        Check if each root_limb_model in the self._root_limb_model property
        still exists and remove those who do no longer exist.
        """
        for stored_limb_model in self._root_limb_models:
            # Remove
            if not pm.objExists(stored_limb_model):
                self._root_limb_models.remove(stored_limb_model)

    def message(self, message: str):
        """
        Display given message in the Maya viewport
        Args:
            message: text message to display
        """
        self.maya_controller.display_hud_message(message)

    def update_pymel_limbs(self):
        """
        Run a check and a convert action on every pymel limbs in the scene
        """
        limb_models = get_limb_models(ignore_referenced=True)
        LOGGER.info(f'Updating {len(limb_models)} limb models...')
        self._report = Report('update', item_type='limb models',
                              max_count=len(limb_models))
        for limb_model in limb_models:
            updater = MayaLimbModelUpdater(limb_model)
            updater.run()
        self.report.print_final_report()
