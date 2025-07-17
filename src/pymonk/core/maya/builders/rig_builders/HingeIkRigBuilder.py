from smks_core.src.logging.singletons import LOGGER
from smks_core.src.pymonk.core.exceptions.builders import (
    JointChainTooShortError)
from smks_core.src.pymonk.core.maya.builders.decorators import log_build
from smks_core.src.pymonk.core.maya.builders.rig_builders.ik_rig_builder\
    import IkRigBuilder
from smks_core.src.pymonk.core.maya.limbs.attributes.limb_attributes import (
    LimbAttribute)
from smks_core.src.pymonk.core.maya.maya_limbs.maya_limb import MayaLimb


class HingeIkRigBuilder(IkRigBuilder):
    """
    Builder for joints like the knee, elbow, interphalangeal (finger or toe),
    which allow movement primarily around a single axis and thus have one
    degree of freedom.
    """
    def __init__(self, limb: MayaLimb):
        super().__init__(limb)

    @log_build
    def build(self):
        """
        create the whole rig of this limb
        """
        # self._pre_build()
        self._lock_fk_axes()
        self._init_attributes()
        self._create_groups()
        self._create_tip_joint()
        for ik in (False, True):
            self._create_kinematics_joints(ik=ik)

        self._rig_fk_attr()
        ik_switch_mode = 1

        if ik_switch_mode == 1:
            if not self.switch_anim:
                self._create_switch_anim()
        elif ik_switch_mode == 2:
            # Poor code design? (breaks modularity)
            # -> try to have all visibility controls on each PymelLimb?
            self._connect_switch_attribute_to_root_switch_anim()

        assert self.fk == 1, (f'Expected fk is reversed ik, '
                              f'got ik = {self.ik_attr}, '
                              f'fk = {self.fk_attr}.')

        self._create_ik_base_anim()
        self._create_ik_handle()

        try:
            self._create_pole_vectors()
        except JointChainTooShortError as e:
            LOGGER.debug(str(e))

        self._blend_joint_chains()
        self._rig_visibility()
        self._connect_ik_state()
        self._add_stretch_and_squash()

        self._create_or_update_limb_anim_set(anim_type_attributes=(
            LimbAttribute.IK_ANIMS,))
        # self._post_build()
