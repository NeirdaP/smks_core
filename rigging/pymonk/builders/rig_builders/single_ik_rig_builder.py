from maya import mel
import pymel.core as pm

from smks_core.logging import LOGGER, Indent
from smks_core.exceptions import AttributeNameError
from smks_core.rigging import DEFAULT_WORLD_UP_AXIS
from smks_core.rigging.pymonk.builders.rig_builders.ik_rig_builder import (
    IkRigBuilder)

from smks_core.rigging.pymonk.limbs.maya_limbs.model.model_attributes import (
    AttributesEnum as Ae)


IK = Ae.IK
IK_JOINTS = Ae.IK_JOINTS
IK_ANIMS = Ae.IK_ANIMS
FK = Ae.FK
SYSTEM_NODES = Ae.SYSTEM_NODES
IK_HANDLES = Ae.IK_HANDLES


class SingleIkRigBuilder(IkRigBuilder):
    """
    Rig builder that creates ik rigging system with Ik-Fk switch.
    """

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def build(self):
        """
        create the whole rig of this limb
        :return:
        :rtype:
        """
        ind = Indent(0)
        self._pre_build()
        self._init_attributes()
        # self._init_global_rig_groups()
        self._create_groups()
        # self._create_tip_joint()
        for ik in (False, True):
            self._create_kinematics_joints(ik=ik)

        self._rig_fk_attr()
        ik_switch_mode = 1
        if ik_switch_mode == 1:
            self._create_switch_anim()
        elif ik_switch_mode == 2:
            # Poor code design? (breaks modularity) -> try to have all visibility
            # controls on each PymelLimb?
            self._connect_switch_attribute_to_root_switch_anim()

        assert self.fk_attr.get() == 1, (f'Expected fk is reversed ik, '
                                         f'got ik = {self.ik_attr}, '
                                         f'fk = {self.fk_attr}.')

        self._create_ik_base_anim()
        # self._create_ik_handle()

        self._blend_joint_chains()
        self._create_children_anims_anchor()
        self._rig_visibility()

        # self._add_stretch_and_squash()

        self._create_or_update_limb_anim_set(
            anim_type_attributes=(Ae.IK_ANIMS,))
        self._post_build()
