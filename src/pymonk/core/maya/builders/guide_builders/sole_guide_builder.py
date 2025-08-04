import pymel.core as pm
from pymel.core.nodetypes import Shape

from smks_core.src.maya.create.locator import create_locator
from smks_core.src.maya.nodes.dag.shapes.enums import MayaShapeType
from smks_core.src.maya.nodes.dg.enums import MayaDgType
from smks_core.src.pymonk.core.maya.builders.guide_builders.guide_builder\
    import GuideBuilder
from smks_core.src.pymonk.core.maya.limbs.attributes.limb_attributes import (
    LimbAttribute)


class SoleGuideBuilder(GuideBuilder):
    @property
    def plane_vertices(self):
        return 4

    def build(self):
        super().build()
        for i, scale_offset in enumerate(([.5, 1, 1], [1.5, 1, 1])):
            guide = self.limb.split_guides[i]
            initial_position = pm.xform(guide, q=True, ws=True, t=True)
            position = [pos * off for pos, off in zip(initial_position,
                                                      scale_offset)]
            pm.xform(guide, ws=True, t=position)

    def _connect_plane_vertices(self, poly_shape: Shape, extra_part: str=None):
        self._check_guides_exist()
        vertices = self.plane_vertices
        if not vertices == 4:
            raise ValueError(f'Expected 4 vertices, got: {vertices}.')
        unique_label = self.unique_label
        side = self.side
        base_guide = self.base_guide
        tip_guide = self.tip_guide
        up_guide = self.up_guide
        naming_convention = self.naming_convention

        settings = ((None, None, None), (-1, -1, None), (-1, -1, 1), (1, 1, 1))

        for i, factors in enumerate(settings):
            if i == 0:
                locator_shape = up_guide.getShape(
                        type=MayaShapeType.LOCATOR.value)
                pm.connectAttr(locator_shape.worldPosition[0],
                               poly_shape.pnts[i])
            else:
                extra_part = f'{extra_part}square_corner{i}'
                square_locator = create_locator(core_name=unique_label,
                        side=side, parent=base_guide,
                        naming_convention=naming_convention,
                        extra_part=extra_part)
                square_locator_shape = square_locator.getShape()
                pm.connectAttr(square_locator_shape.worldPosition[0],
                               poly_shape.pnts[i])
                md_type = MayaDgType.MULTIPLY_DIVIDE
                name = naming_convention.get_name(unique_label, md_type,
                        side=side, extra_part=extra_part)
                square_md = pm.createNode(md_type.value, n=name)
                pm.connectAttr(up_guide.tx, square_md.input1X)
                pm.connectAttr(up_guide.ty, square_md.input1Y)
                if factors[2] is None:
                    pm.connectAttr(up_guide.tz, square_md.input1Z)
                    square_md.input2.set(factors[0], factors[1], 1)
                else:
                    pm.connectAttr(tip_guide.tz, square_md.input1Z)
                    square_md.input2.set(*factors)
                pm.connectAttr(square_md.output, square_locator.t)
                self.connect_multi(square_locator,
                                   LimbAttribute.GUIDE_SYSTEM_NODES)
