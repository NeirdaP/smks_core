from smks_core.src.pymonk.core.maya.builders.decorators import log_build
from smks_core.src.pymonk.core.maya.builders.rig_builders.ik_rig_builder\
    import IkRigBuilder

from smks_core.src.pymonk.core.maya.limbs.attributes.limb_attributes import (
    LimbAttribute)


class SingleIkRigBuilder(IkRigBuilder):
    """
    Rig builder that creates ik rigging system with Ik-Fk switch.
    """

    @log_build
    def build(self):
        """
        create the whole rig of this limb
        """
        # self._pre_build()
        self._init_attributes()
        self._create_groups()
        for ik in (False, True):
            self._create_kinematics_joints(ik=ik)

        self._rig_fk_attr()
        ik_switch_mode = 1
        if ik_switch_mode == 1:
            self._create_switch_anim()
        elif ik_switch_mode == 2:
            # Poor code design? (breaks modularity) -> try to have all
            # visibility
            # controls on each PymelLimb?
            self._connect_switch_attribute_to_root_switch_anim()

        assert self.limb.fk_attr.get() == 1, (f'Expected fk is reversed ik, '
                                         f'got ik = {self.limb.ik_attr}, '
                                         f'fk = {self.limb.fk_attr}.')

        self._create_ik_base_anim()
        self._duplicate_guide_jnt_shape(self.limb.guide_joints[0],
                                        self.limb.ik_base_anim)

        self._blend_joint_chains()
        self._create_children_anims_anchor()
        self._rig_visibility()

        self._create_or_update_limb_anim_set(
            anim_type_attributes=(LimbAttribute.IK_ANIMS,))
        # self._post_build()
