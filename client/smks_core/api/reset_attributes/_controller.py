# Maya
from typing import List

from smks_core.api.reset_attributes._model import ResetAttributesModel
from smks_core.src.logging.singletons import LOGGER
from smks_core.src.maya.animation.pymel import reset_items_attrs
from smks_core.src.maya.facades.maya_scene_facade import MayaSceneFacade
from smks_core.src.maya.facades.rigging_facade import MayaRiggingFacade

# Qt
from smks_core.src.qt.dialogs.reset_attributes_widget import (
    ResetAttributesMayaWidget)

from smks_core.src.qt.observer_pattern import connect_signals_to_slots


class ResetAttributesController:
    def __init__(self, model: ResetAttributesModel,
                 view: ResetAttributesMayaWidget):

        self._maya_scene = MayaSceneFacade()
        self._rigging_facade = MayaRiggingFacade()
        self._model = model
        self._view = view

        self._signals_to_slots = {
            view.translate_attributes_changed: model.set_reset_translates,
            view.rotate_attributes_changed: model.set_reset_rotates,
            view.scale_attributes_changed: model.set_reset_scales,
            view.user_defined_attributes_changed:
                model.set_reset_user_defined_attributes,
            view.reset_attr_clicked: self._reset_attr,
        }
        connect_signals_to_slots(self._signals_to_slots)

    # region Properties
    @property
    def model(self):
        return self._model

    @property
    def view(self):
        return self._view

    @property
    def maya_scene(self) -> MayaSceneFacade:
        return self._maya_scene

    @property
    def rigging_facade(self):
        return self._rigging_facade

    @property
    def selected_transform_names(self) -> List[str]:
        return self.maya_scene.selected_transform_names

    @property
    def ignored_channels(self):
        return self.model.ignored_channels
    # end region

    # region Public Properties
    def run(self):
        self.view.show()
    # endregion

    # region Private Properties
    def _reset_attr(self):
        # reset_items_attrs(self.selected_transforms, self.ignored_channels)
        LOGGER.info('Resetting selected attributes...')
        selected_transform_names = self.selected_transform_names
        ignored_channels = self.model.ignored_channels
        LOGGER.info(f'ignored_channels: {ignored_channels}')
        for controller in selected_transform_names:
            LOGGER.info(f'\tcontroller: {controller}')
            self.rigging_facade.reset_anim_controller(
                    str(controller), user_attr_exceptions=ignored_channels)
    # endregion
