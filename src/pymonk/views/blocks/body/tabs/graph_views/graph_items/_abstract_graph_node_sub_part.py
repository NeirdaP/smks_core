from typing import Any

from qtpy.QtWidgets import QGraphicsItem
from qtpy.QtGui import QTextOption
from qtpy.QtCore import Qt

from smks_core.src.pymonk.views.blocks.body.tabs.graph_views.graph_items._abstract_graph_node import \
    SmartGraphicsItem


class _AbstractGraphNodeSubPart(SmartGraphicsItem):
    def __init__(self, parent=None):
        super().__init__(parent=parent)
        self.setFlag(QGraphicsItem.ItemIsMovable, False)
        self.setFlag(QGraphicsItem.ItemSendsGeometryChanges, False)

    @property
    def text_option(self):
        text_option = QTextOption()
        text_option.setAlignment(Qt.AlignCenter)
        text_option.setWrapMode(QTextOption.WrapAnywhere)
        return text_option

    @property
    def default_color(self):
        return Qt.green

    def itemChange(self, change, value) -> Any:
        """
        Subclassing of built function that watches any change on Graph items.
        If an item position change occurs, update the edges linking the nodes
        together.
        Args:
            change: type of change
            value:

        Returns:
            inherited return value from mother class.itemChange method
        """
        return super().itemChange(change, value)
