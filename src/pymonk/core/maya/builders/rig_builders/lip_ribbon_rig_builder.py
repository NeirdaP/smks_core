import pymel.core as pm
from smks_core.src.pymonk.core.maya.builders.decorators import log_build
from smks_core.src.pymonk.core.maya.builders.rig_builders.\
    _base_ribbon_rig_builder import _BaseRibbonRigBuilder
from smks_core.src.pymonk.core.maya.limbs.attributes.limb_attributes import \
    LimbAttribute


class LipRibbonRigBuilder(_BaseRibbonRigBuilder):
    """
    Ribbon Rig builder that creates Ribbon from skin_joints.
    """

    @log_build
    def build(self):
        """
        Create an n subdivisions nurbs plane with sticky joints on it.
        """
        # self._pre_build()
        self._tmp_check_display_attributes()
        # try:
        #     self._create_tip_joint()
        # except ExistingTipJointError as e:
        #     LOGGER.warning(str(e))

        self._initialize_parameters()
        self._initialize_limb_system_grp()

        self._create_bend_system_grp()
        self._create_nurbs_surface_geometry()
        self._create_follicles()
        self._create_joints()

        self._create_skin_proxy_curve()

        if self.use_history:
            self._skin_length_build_curves()
            self._rebuild_straight_curves()
            self._blendshape_curves()
        else:
            self.skin_geometry()

        self._tmp_check_display_attributes()
        self._create_anims()

        self._get_length_curve_from_ribbon_geometry()
        self._get_length_attr(self.length_curve)

        self._initialize_attribute(LimbAttribute.STRETCH_AMOUNT)
        self._initialize_attribute(LimbAttribute.VOLUME_PRESERVATION_AMOUNT)

        self._add_volume_preservation(self.limb.follower_skin_joints)
        self._add_skin_proxy()
        pm.select(self.limb_system_grp, replace=True)
        self._attach_ribbon()
        self._update_rest_length()

        self._create_or_update_limb_anim_set(anim_type_attributes=(
            LimbAttribute.BEND_ANIMS, LimbAttribute.BEND_EXTREME_ANIMS,
            LimbAttribute.MICRO_ANIMS))  # self._post_build()
