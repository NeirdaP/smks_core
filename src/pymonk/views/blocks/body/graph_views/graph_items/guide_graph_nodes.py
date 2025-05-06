from qtpy.QtCore import Qt

from smks_core.src.pymonk.core.maya.limb_part_tools.guides.enums import GuideType
from smks_core.src.pymonk.views.blocks.body.graph_views.graph_items._abstract_graph_node_sub_part import \
    _AbstractGraphNodeSubPart


class GuideGraphNode(_AbstractGraphNodeSubPart):

    @property
    def default_color(self):
        return Qt.magenta

    # @property
    # def brush(self):
    #     return QBrush(Qt.NoBrush)

    def paint(self, painter, option, widget):
        """
        """
        super().paint(painter, option, widget)

        # Paint Main Shape ----------------------------------------------------
        painter.drawRoundedRect(self.boundingRect(), *self.corner_radii)

        # Paint Text Label ----------------------------------------------------
        painter.drawText(self.label_rect, self.label, self.text_option)


class BaseGuideGraphNode(GuideGraphNode):
    _label = GuideType.BASE


class TipGuideGraphNode(GuideGraphNode):
    _label = GuideType.TIP


class UpGuideGraphNode(GuideGraphNode):
    _label = GuideType.UP


class SplitGuideGraphNode(GuideGraphNode):
    _label = GuideType.SPLIT
