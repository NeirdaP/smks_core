from pymel.core import Attribute
from pymel.core.nodetypes import BlendColors, Condition

from smks_core.src.logging import LOGGER
from smks_core.src.maya.nodes.attributes.utils import add_model_attribute
from smks_core.src.maya.nodes.dg.enums import MayaDgType
from smks_core.src.pymonk.core.maya.builders.decorators import log_build
from smks_core.src.pymonk.core.maya.builders.rig_builders.fk_rig_builder\
    import FkRigBuilder
from smks_core.src.pymonk.core.maya.limb_type_tools import (
    get_maya_limb_of_build_type)
from smks_core.src.pymonk.core.maya.limbs.attributes.limb_attributes import (
    LimbAttribute)
from smks_core.src.pymonk.core.maya.maya_limbs.maya_limb import MayaLimb


class UpperJawPostRigBuilder(FkRigBuilder):
    """
    RigBuilder that should be run last, after every other builder.
    """
    def __init__(self, limb):
        super().__init__(limb)
        self.allowed_elements.update({
            LimbAttribute.FK_CHAIN_CONNECTED_ANIM_NULLS,
            LimbAttribute.STICKY_LIPS,
        })

    # region Public Methods
    @log_build
    def build(self):
        LOGGER.info(f'Building UpperJawPostRigBuilder on {self.limb}')
        jaw = get_maya_limb_of_build_type('jaw')
        upper_jaw_rot_attr = self._get_sticky_lips_blend_attr(jaw)
        self._create_fk_anim_connected_nulls()
        nulls = self.fk_chain_connected_anim_nulls
        assert nulls, f'Expected fk_chain_connected_anim_nulls, got: {nulls}'
        upper_jaw_rot_attr.connect(nulls[0].r)
    # endregion

    # region Private Methods
    @staticmethod
    def _add_sticky_lips_attr(jaw_anim):
        """Add a sticky_lips attribute on jaw anim controller."""
        return add_model_attribute(f'{jaw_anim}',
                                               LimbAttribute.STICKY_LIPS)

    def _get_jaw_open_condition_attr(self, jaw_skin):
        cnd: Condition = self._create_node(MayaDgType.CONDITION, 'jaw')
        jaw_skin.rx.connect(cnd.firstTerm)
        cnd.secondTerm.set(0)
        cnd.operation.set(4)  # Less Than
        jaw_skin.rx.connect(cnd.colorIfTrueR)  # connect only RotX (open-close)
        cnd.colorIfTrueG.set(0)
        cnd.colorIfTrueB.set(0)
        cnd.colorIfFalse.set(0, 0, 0)
        return cnd.outColor

    def _get_sticky_lips_blend_attr(self, jaw: MayaLimb) -> Attribute:
        """
        - Create a new sticky_lips attribute on jaw.fk_anim[0]
        - use a condition to detect jaw open (+RotX)
        - use a blendColors to blend between open-close and sticky lips modes
        Args:
            jaw:

        Returns:
            Blended Rotation Attribute (Double3)
        """
        jaw_skin = jaw.skin_joints[0]
        jaw_anim = jaw.fk_anims[0]

        # sticky lips attr
        sticky_lips_attr = self._add_sticky_lips_attr(jaw_anim)

        jaw_open_condition_attr = self._get_jaw_open_condition_attr(jaw_skin)


        # sticky lips blending
        blend: BlendColors = self._create_node(MayaDgType.BLEND_COLORS,
                                               'sticky_lips')
        sticky_lips_attr.connect(blend.blender)
        jaw_skin.r.connect(blend.color1)  # connect all axes (chew)
        jaw_open_condition_attr.connect(blend.color2)

        return blend.output
    # endregion
