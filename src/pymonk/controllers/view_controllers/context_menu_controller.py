from smks_core.src.logging.singletons import LOGGER
from smks_core.src.pymonk.views.context_menus.asset_context_menus import AssetEditMenu
from smks_core.src.pymonk.views.context_menus.limb_context_menus import \
    LimbEditMenu
from smks_core.src.qt.widgets.context_menu import(
    ContextMenu)


class ContextMenuController(object):

    def __init__(self, view):
        self._view = view

    def get_and_open_context_menu(self):
        """
        Get the appropriate context menu (Limb or Asset) and then ask the
        view to place it
        """
        menu = self._get_context_menu()
        self._view.place_and_open_context_menu(menu)

    def _get_context_menu(self) -> ContextMenu:
        """
        Returns (LimbContextMenu, CharacterContextMenu, ContextMenu):
            Either a LimbContextMenu instance, or a AssetContextMenu
            depending on the fact that some graph nodes are hovered or not.
        """
        graph = self._view.current_graph
        model = graph.model
        hovered_graph_nodes = self._view.hovered_graph_nodes
        LOGGER.info(f'hovered_graph_nodes: {hovered_graph_nodes}')
        if hovered_graph_nodes:
            context_menu = LimbEditMenu()
            context_menu.set_model(model)
        else:
            context_menu = AssetEditMenu()

        context_menu.set_controller(self)
        return context_menu