from qtpy.QtCore import Signal, QPoint, Qt

from smks_core.src.logging.singletons import LOGGER
from smks_core.src.pymonk.views.blocks.body.graph_views.\
    maya_like_graphics_view import MayaLikeGraphicsView


class GraphicsView(MayaLikeGraphicsView):
    # region Signals
    context_menu_requested = Signal(QPoint)

    # endregion

    def __init__(self, scene, asset_name=None, parent=None):
        super().__init__(scene, parent=parent)
        self._read_only = False

        self.asset_name = asset_name

        self.setInteractive(True)
        # Enable mouse tracking to receive mouse move events
        self.setMouseTracking(True)
        self.customContextMenuRequested.connect(
                self.context_menu_requested.emit)

    # region Public Methods
    def connect_context_menu_signal(self):
        """
        Make sure the customContextMenuRequested is connected only once by
        trying to disconnect it first.
        """
        self.setContextMenuPolicy(Qt.CustomContextMenu)
        try:
            self.customContextMenuRequested.disconnect()
        except RuntimeError as e:
            LOGGER.debug(str(e))
    # endregion
