from smks_core.src.logging.singletons import LOGGER
from smks_core.src.pymonk.api.controllers.pycoeur_anim_controller import (
    PycoeurAnimController)
from smks_core.src.pymonk.api.controllers.pycoeur_limb_controller import (
    PycoeurLimbController)
from smks_core.src.pymonk.views.context_menus.anim_context_menu import (
    AnimAnimateMenu)
from smks_core.src.pymonk.views.context_menus.limb_context_menus import (
    LimbAnimateMenu)

from smks_core.src.python.time import measure_elapsed_time

from smks_core.src.pymonk.controllers.view_controllers.\
    _pymonk_graph_view_controller import _PymonkGraphViewController
from smks_core.src.pymonk.controllers.view_controllers.pymonk_view_controller\
    import PymonkViewController
from smks_core.src.pymonk.core.exceptions.views import GraphFocusError
from smks_core.src.pymonk.models.pymonk_editable_model import (
    PymonkEditableModel)
from smks_core.src.pymonk.views.context_menus.asset_context_menus import (
    AssetAnimateMenu)
from smks_core.src.pymonk.views.pycoeur_maya_widget import (
    PycoeurMayaWidget)


class PycoeurMainController:
    """
    PycoeurController class.
    This class is a controller for the Pycoeur view. It provides methods for
    handling user input and interacting with the models.
    """
    def __init__(self, model: PymonkEditableModel, view: PycoeurMayaWidget):
        """

        Args:
            model: The models for the view.
            view: The view for the controller.
        """
        super().__init__(model, view)
        self.graph_controller = _PymonkGraphViewController(model.graph, view)
        model.graph.read_only = True  # TODO - Use read only model instead?

        self._model = model
        self._view = view

    @property
    def selected_asset(self):
        return self._model.selected_asset

    @property
    def hovered_limb(self):
        return self.graph_controller.hovered_limb

    @property
    def hovered_anim(self):
        return self.graph_controller.hovered_anim

    @measure_elapsed_time
    def _get_context_menu(self):
        """
        Gets the context menu for the view.

        Returns:
            A context menu for the view.
        """
        anim = self.hovered_anim
        if anim:
            context_menu = AnimAnimateMenu()
            context_menu.set_model(self._view.current_graph.model)
            controller = PycoeurAnimController(anim)
            context_menu.set_controller(controller)
            return context_menu

        limb = self.hovered_limb
        LOGGER.info(f'self.hovered_limb: {limb}')
        if limb:
            context_menu = LimbAnimateMenu()
            context_menu.set_model(self._view.current_graph.model)
            controller = PycoeurLimbController(limb)
            context_menu.set_controller(controller)
            return context_menu

        asset = self.selected_asset
        if asset:
            context_menu = AssetAnimateMenu()
            # controller = PycoeurAssetController(asset, self.model, self.view)
            controller = PymonkViewController(self._model, self._view,
                                              logger=self._logging.logger)
            context_menu.set_controller(controller)
            return context_menu

        raise GraphFocusError('Expected either an anim controller, a limb '
                              'or an asset focus. '
                              'Where the fuck did you click?!')
