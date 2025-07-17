from smks_core.src.logging.singletons import LOGGER
from smks_core.src.pymonk.core.maya.builders.decorators import log_build
from smks_core.src.pymonk.core.maya.builders.rig_builders.HingeIkRigBuilder import \
    HingeIkRigBuilder
from smks_core.src.pymonk.core.maya.limbs.attributes.limb_attributes import LimbAttribute
from smks_core.src.pymonk.core.exceptions.builders import JointChainTooShortError


class FingerIkRigBuilder(HingeIkRigBuilder):
    """
    Rig builder that creates ik rigging system with Ik-Fk switch.
    """
    @log_build
    def build(self):
        """
        create the whole rig of this limbs
        """
        # self._pre_build()
        self._init_attributes()
        self._init_global_rig_groups()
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
            anim_type_attributes=(LimbAttribute.IK_ANIMS,))
        # self._post_build()
