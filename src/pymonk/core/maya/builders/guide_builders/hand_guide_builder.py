from smks_core.src.maya.nodes.xforms.enums import RotateOrder
from smks_core.src.pymonk.core.maya.builders.guide_builders.guide_builder\
    import GuideBuilder


class HandGuideBuilder(GuideBuilder):
    @property
    def rotate_order(self) -> RotateOrder:
        return RotateOrder.ZXY
