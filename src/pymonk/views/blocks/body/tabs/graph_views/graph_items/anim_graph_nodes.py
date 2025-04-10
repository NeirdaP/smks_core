from qtpy.QtCore import Qt
from qtpy.QtGui import QPainter

from smks_core.src.pymonk.views.blocks.body.tabs.graph_views.graph_items._abstract_graph_node_sub_part import \
    _AbstractGraphNodeSubPart


class AnimGraphNode(_AbstractGraphNodeSubPart):
    @property
    def default_color(self):
        return Qt.darkGray


class FkAnim(AnimGraphNode):
    @property
    def default_color(self):
        return Qt.blue

    def paint(self, painter, option, widget):
        """
        """
        super().paint(painter, option, widget)
        painter.drawEllipse(*self.center, *self.dimensions)
        painter.drawText(self.label_rect, self.label, self.text_option)


class IkAnim(AnimGraphNode):
    @property
    def default_color(self):
        return Qt.cyan

    def paint(self, painter, option, widget):
        """
        """
        super().paint(painter, option, widget)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.drawRoundedRect(self.boundingRect(), *self.corner_radii)
        painter.drawText(self.label_rect, self.label, self.text_option)


class IkPvAnim(IkAnim):
    @property
    def default_color(self):
        return Qt.cyan

    def paint(self, painter, option, widget):
        """
        """
        super().paint(painter, option, widget)

        # Draw horizontal line of the cross
        width, height = self.dimensions
        half_width = width // 2
        half_height = height // 2

        painter.drawLine(-half_width, 0, half_width, 0)
        # Draw vertical line of the cross
        painter.drawLine(0, -half_height, 0, half_height)

        # Paint Text Label ----------------------------------------------------
        painter.drawText(self.label_rect, self.label, self.text_option)


class BendAnim(AnimGraphNode):
    @property
    def default_color(self):
        return Qt.magenta

    def paint(self, painter, option, widget):
        """
        """
        super().paint(painter, option, widget)
        painter.drawRoundedRect(self.boundingRect(), *self.corner_radii)
        painter.drawText(self.label_rect, self.label, self.text_option)


class BendExtremeAnim(AnimGraphNode):
    @property
    def default_color(self):
        return Qt.magenta

    def paint(self, painter, option, widget):
        """
        """
        super().paint(painter, option, widget)
        painter.drawRoundedRect(self.boundingRect(), *self.corner_radii)
        painter.drawText(self.label_rect, self.label, self.text_option)


class MicroAnim(AnimGraphNode):
    @property
    def default_color(self):
        return Qt.darkCyan

    def paint(self, painter, option, widget):
        """
        """
        super().paint(painter, option, widget)
        painter.drawRoundedRect(self.boundingRect(), *self.corner_radii)
        painter.drawText(self.label_rect, self.label, self.text_option)
