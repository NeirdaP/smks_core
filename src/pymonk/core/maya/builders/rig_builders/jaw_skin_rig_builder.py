import pymel.core as pm
from pymel.core import Attribute
from pymel.core.nodetypes import BlendColors, Condition

from smks_core.src.logging import LOGGER
from smks_core.src.maya.nodes.attributes.utils import add_model_attribute
from smks_core.src.maya.nodes.dg.enums import MayaDgType
from smks_core.src.pymonk.core.maya.builders.rig_builders.skin_rig_builder\
    import SkinRigBuilder
from smks_core.src.pymonk.core.maya.limbs.attributes.limb_attributes import (
    LimbAttribute)


class JawSkinRigBuilder(SkinRigBuilder):
    def __init__(self, limb):
        super().__init__(limb)
        self.allowed_elements.update({LimbAttribute.MOUTH_CLOSED, })

    @property
    def blend_skins(self):
        return self.limb.blend_skin_joints
    @property
    def blend_attrs(self):
        return [f'{_}.{LimbAttribute.ORIENT_BLEND}' for _ in self.blend_skins]


    # region Public Method
    def build(self):
        super().build()

        LOGGER.info(f'Building UpperJawPostRigBuilder on {self.limb}')

        mouth_closed_attr = self._add_mouth_closed_attr()
        LOGGER.info(f'mouth_closed_attr: {mouth_closed_attr}')

        # jaw_blend_rotation_attr = self._get_jaw_open_blend_attr(
        #         mouth_closed_attr)
        # LOGGER.info(f'jaw_blend_rotation_attr: {jaw_blend_rotation_attr}')

        upper_blend_attr, lower_blend_attr = self.blend_attrs
        in_min = LimbAttribute.ORIENT_BLEND.min_value
        in_max = LimbAttribute.ORIENT_BLEND.max_value
        out_max = 0.5
        for attr, out_min, extra_part in  [(upper_blend_attr, 0, 'upper_jaw'),
                                           (lower_blend_attr, 1, 'lower_jaw')]:
            remap_attr = self._get_remap_attr(mouth_closed_attr,
                                              in_min, in_max, out_min, out_max,
                                              extra_part)
            remap_attr.connect(attr)
    # endregion

    # region Private Methods
    def _connect_fk_controllers(self):
        """
        Connect each fk controller either to corresponding skin_joint,
        if not already receiving connections, or to corresponding fk_joint (
        may occur if IK Rig has been built).
        Raises:
            AssertionError: if the first skin joint is not connected to the
            fix_skin limb attribute.
        """
        fk_joints = self.limb.fk_joints
        skin_joints = self.limb.skin_joints
        first_skin = skin_joints[0]
        fix_skin = skin_joints[0]

        LOGGER.info(f'first_skin: {first_skin}')
        LOGGER.info(f'fix_skin: {fix_skin}')

        assert str(first_skin) == str(fix_skin), (
            f'Expected the first_skin to be the same as fix_skin , got: '
            f'{first_skin} and {fix_skin}.')

        jaw_skin = fk_joints if fk_joints else skin_joints[1]
        fk_anim = self.limb.fk_anims[0]

        orig_null, connected_skin_null = self._get_orig_and_connected_nulls(
                jaw_skin, i=0)

        self._constraint_parent_tip_joint(fix_skin, orig_null, fk_anim)

        assert fk_anim, f'Expected fk_controller, got: {fk_anim}'
        assert jaw_skin, f'Expected joint, got: {jaw_skin}'

        self._constrain_transforms(fk_anim, jaw_skin)
        self._connect_scales(fk_anim, jaw_skin)

        connected_anim_nulls = self.limb.fk_chain_connected_anim_nulls
        if self.limb.rig_mode_is_connection and connected_anim_nulls:
            self._connect_fk_chain_connected_nulls(connected_anim_nulls[0],
                                                   connected_skin_null)

    def _add_mouth_closed_attr(self):
        """Add a sticky_lips attribute on jaw anim controller."""
        jaw_anim = self.limb.fk_anims[0]
        return add_model_attribute(f'{jaw_anim}',
                                   LimbAttribute.MOUTH_CLOSED)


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

    def _get_jaw_open_blend_attr(self, mouth_close_attr) -> Attribute:
        """
        - Create a new sticky_lips attribute on jaw.fk_anim[0]
        - use a condition to detect jaw open (+RotX)
        - use a blendColors to blend between open-close and sticky lips modes

        Returns:
            Blended Rotation Attribute (Double3)
        """
        jaw_skin = self.limb.skin_joints[1]

        jaw_open_condition_attr = self._get_jaw_open_condition_attr(jaw_skin)

        # sticky lips blending
        blend: BlendColors = self._create_node(MayaDgType.BLEND_COLORS,
                                               'sticky_lips')
        mouth_close_attr.connect(blend.blender)
        jaw_skin.r.connect(blend.color1)  # connect all axes (chew)
        jaw_open_condition_attr.connect(blend.color2)

        return blend.output

    def _get_remap_attr(self, input_attr,
                        in_min: float, in_max: float,
                        out_min: float, out_max: float,
                        extra_part: str):
        blend_rv = self._create_node(MayaDgType.REMAP_VALUE,
                                     extra_part=extra_part)
        pm.connectAttr(input_attr, blend_rv.inputValue)
        blend_rv.inputMin.set(in_min)
        blend_rv.inputMax.set(in_max)
        blend_rv.outputMin.set(out_min)
        blend_rv.outputMax.set(out_max)
        return blend_rv.outValue
    # endregion
