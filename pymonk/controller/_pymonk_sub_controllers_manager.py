import pymel.core as pm

from smks_core.logging import LOGGER
from smks_core.pymonk.assets.maya_asset import MayaAsset
from smks_core.pymonk.limbs.maya_limbs.maya_limb_model_manager import (
    MayaLimbModelManager)
from smks_core.pymonk.limbs.maya_limbs.maya_limb_model_updater import (
    MayaLimbModelUpdater)

from smks_core.pipe.kabaret.burrow.burrow_controller import BurrowController

from smks_core.pymonk.limbs.maya_limbs.pymel_limbs.pymonk_maya_controller \
    import PymonkMayaController
from smks_core.pymonk.enums.pymonk_enum import PymonkEnum
from smks_core.pymonk.assets.asset_controller import AssetController
from smks_core.pymonk.exceptions import (MultipleRootsError,
                                         UndeclaredPipeControllerError)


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
        # self._asset_properties = AssetProperties()
        self._asset_controller = AssetController()
        self._maya_controller = PymonkMayaController()
        # self._pipe_controller = BurrowController()
        self._pipe_controller = None

    # @property
    # def asset_properties(self):
    #     return self._asset_properties

    @property
    def asset_controller(self):
        return self._asset_controller

    @property
    def pipe_controller(self):
        """
        The pipe conttroller needs to be declared later on by classes that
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

    def set_pipe_controller(self, pipe_controller: BurrowController):
        self._pipe_controller = pipe_controller

    def get_item_color(self, item):
        """
        Get the color name based on the shape's overrideColor of given item.
        :param item: Maya transform
        :type item: pm.nt.Transform, pm.nt.Joint
        :return: color name
        :rtype: str
        """
        return self.maya_controller.get_item_color(item)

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
            _root_limb_models = (
                MayaLimbModelManager.get_limb_models_of_type(
                    PymonkEnum.ROOT, side=None,
                    ignore_referenced=self.ignore_referenced_roots))
            self._remove_ghost_root_limb_models()
            for root_limb_model in _root_limb_models:
                if root_limb_model not in self._root_limb_models:
                    self._root_limb_models.append(root_limb_model)
        return self._root_limb_models

    @property
    def assets(self):
        """
        Return all the scenes assets, based on existing LimbModels of type
        root.
        :return: list of Asset instances for each root LimbModel in the scene.
        :rtype: list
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
                    self._assets.append(MayaAsset(root_limb_model))
        return self._assets

    @property
    def asset_names(self):
        """
        :return: list of every asset name.
        :rtype: list
        """
        _asset_names = [asset.name for asset in self.assets]
        return _asset_names

    @property
    def asset_namespaces(self):
        """
        :return: list of every asset name.
        :rtype: list
        """
        _asset_namespaces = [limb_model.namespace()
                             for limb_model in self.root_limb_models]
        return _asset_namespaces

    #  __          __        ___          __   __   ___ ___
    # /__` | |\ | / _` |    |__      /\  /__` /__` |__   |
    # .__/ | | \| \__> |___ |___    /~~\ .__/ .__/ |___  |
    #
    @property
    def asset_name(self):
        return self.asset.name

    @property
    def asset(self):
        """
        Return the only asset in the scene if any, otherwise return None.
        :return:
        :rtype:
        :raises:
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
    def root_limb_model(self):
        return self.asset.model

    def _remove_ghost_root_limb_models(self):
        """
        Check if each root_limb_model in the self._root_limb_model property
        still exists and remove those who do no longer exist.
        """
        for stored_limb_model in self._root_limb_models:
            # Remove
            if not pm.objExists(stored_limb_model):
                self._root_limb_models.remove(stored_limb_model)

    def message(self, message):
        """
        Display given message in the Maya viewport
        :param message: text message to display
        :type message: str
        """
        self.maya_controller.display_hud_message(message)

    def update_pymel_limbs(self):
        """
        Run a check and a convert action on every pymel limbs in the scene
        """
        for pymel_limb in self.asset.get_limb_models(ignore_referenced=True):
            updater = MayaLimbModelUpdater(pymel_limb)
            updater.check_missing_attributes()
            updater.run()
            try:
                updater.add_missing_guide_attributes()
            except Exception as e:
                LOGGER.warning(str(e))
