from typing import Union, List, Optional

import pymel.core as pm
from pymel.core.nodetypes import Transform, Joint

from smks_core.logging import LOGGER
from smks_core.logging.report import Report
from smks_core.pymonk.api.limb_models import get_root_limb_models
from smks_core.pymonk.assets.maya.limbs.maya_limb_model_updater import (
    MayaLimbModelUpdater)
from smks_core.pymonk.assets.maya.maya_asset import MayaAsset
from smks_core.pymonk.controllers.pymonk_pipe_controller import (
    PymonkPipeController)

from smks_core.pymonk.controllers.pymonk_maya_controller import (
    PymonkMayaController)
from smks_core.pymonk.exceptions import (MultipleRootsError,
                                         UndeclaredPipeControllerError,
                                         MissingBuildTypeAttributeError)
from smks_core.python.lists import print_list


class _PymonkSubControllersManager(object):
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
        self._report = Report('Auto-rig', item_type='limb')

    # @property
    # def asset_properties(self):
    #     return self._asset_properties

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
    def maya_controller(self):
        return self._maya_controller

    @property
    def selected_fk_anims(self):
        return self.maya_controller.selected_controllers

    @property
    def ignore_referenced_roots(self):
        return True

    @property
    def root_limb_models(self):
        """
        Store limb_models in a class attribute.
        :return:
        """
        if not self._root_limb_models:
            _root_limb_models = get_root_limb_models(
                    ignore_referenced=self.ignore_referenced_roots)
            self._remove_ghost_root_limb_models()
            for root_limb_model in _root_limb_models:
                if root_limb_model not in self._root_limb_models:
                    self._root_limb_models.append(root_limb_model)
        return self._root_limb_models

    def get_maya_asset_from_root_limb_model(self,
                                            root_limb_model) -> MayaAsset:
        try:
            return MayaAsset(root_limb_model)
        except MissingBuildTypeAttributeError as e:
            LOGGER.error(f'{e} occurred when trying to get a MayaAsset from '
                         f'{root_limb_model}.')
            LOGGER.info('Updating pymel_limbs.')
            self.update_pymel_limbs()
            LOGGER.info('Updated pymel_limbs.')
            # return MayaAsset(root_limb_model)

    @property
    def assets(self) -> List[MayaAsset]:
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
            stored_limb_models = [asset.model for asset in self._assets]
            for root_limb in self._assets:
                if root_limb.model not in root_limb_models:
                    self._assets.remove(root_limb)
            for root_limb_model in root_limb_models:
                if root_limb_model not in stored_limb_models:
                    asset = self.get_maya_asset_from_root_limb_model(
                            root_limb_model)
                    if asset:
                        self._assets.append(asset)

        print_list(self._assets, 'self._assets')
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
    def asset(self) -> Optional[MayaAsset]:
        """
        Returns:
            Single MayaAsset instance in the scene if any, or None.
        Raises:
            MultipleRootsError: if more than one asset
        """
        assets = self.assets
        if not assets:
            return
        amount = len(assets)
        if amount > 1:
            raise MultipleRootsError(f'Expected only one root, got: {amount}.')
        asset = assets[0]
        return asset

    @property
    def root_limb_model(self):
        return self.asset.model

    @property
    def report(self):
        return self._report

    def get_item_color(self, item: Union[Transform, Joint]) -> str:
        """
        Get the color name based on the shape's overrideColor of given item.
        Args:
            item: transform node.

        Returns:
            Color name
        """
        return self.maya_controller.get_item_color(item)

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
        limb_models = self.asset.get_limb_models(ignore_referenced=True)
        LOGGER.info(f'Updating {len(limb_models)} limb models...')
        self._report = Report('update', item_type='limb models',
                              max_count=len(limb_models))
        for pymel_limb in limb_models:
            updater = MayaLimbModelUpdater(pymel_limb)
            updater.check_missing_attributes()
            updater.run()
            try:
                updater.add_missing_guide_attributes()
                self.report.add_success(pymel_limb)
            except Exception as e:
                LOGGER.warning(str(e))
                self.report.add_exception(e)
        self.report.print_final_report()
