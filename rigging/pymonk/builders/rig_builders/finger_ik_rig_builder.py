from smks_core.logging import LOGGER
from smks_core.rigging.pymonk.builders.rig_builders.ik_rig_builder import (
    IkRigBuilder)
from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.pymel_limb_attributes import \
    AttributesEnum
from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.pymel_limb_exceptions import \
    JointChainTooShortError


class FingerIkRigBuilder(IkRigBuilder):
    """
    Rig builder that creates ik rigging system with Ik-Fk switch.
    """
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def build(self):
        """
        create the whole rig of this limbs
        :return:
        :rtype:
        """
        self._pre_build()
        self._init_attributes()
        self._init_global_groups()
        self._create_groups()
        self._create_tip_joint()

        self._create_kinematics_joints(ik=False)
        self._create_kinematics_joints(ik=True)

        self._rig_fk_attr()
        self._create_ik_base_anim()
        self._create_ik_handle()

        try:
            self._create_pole_vectors()
        except JointChainTooShortError as e:
            LOGGER.debug(str(e))

        self._blend_joint_chains()
        self._rig_visibility()

        # Not needed for fingers
        # self._add_stretch_and_squash()

        self._create_or_update_limb_anim_set(
            anim_type_attributes=(AttributesEnum.IK_ANIMS,))
        self._post_build()