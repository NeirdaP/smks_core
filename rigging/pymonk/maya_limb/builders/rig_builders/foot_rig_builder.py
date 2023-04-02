import pymel.core as pm
from smks_core.logging import LOGGER
from smks_core.rigging.pymonk.maya_limb.builders.rig_builders.ik_rig_builder \
    import IkRigBuilder
from smks_core.rigging.pymonk.maya_limb.pymel_limb_attributes import \
    AttributesEnum

SYSTEM_NODES = AttributesEnum.SYSTEM_NODES


class FootRigBuilder(IkRigBuilder):
    """
    Rig builder that creates ik rigging system with Ik-Fk switch.
    """
    def __init__(self, pymel_limb, limb_settings):
        super(FootRigBuilder, self).__init__(pymel_limb, limb_settings)

    def _create_foot_ik_controller(self):
        matrix = pm.xform(self.ik_joints[0], q=True, ws=True, matrix=True)
        foot_ik_anim_null = self._create_null(
            'ik', parent=self.parent_controllers[-1], matrix=matrix)
        # position = pm.xform(self.ik_joints[0], q=True, ws=True, t=True)
        # pm.xform(foot_ik_anim_null, ws=True, t=position)
        foot_ik_anim = self._create_ik_controller(
            'ik', shape_preset='Cube', parent=foot_ik_anim_null, matrix=matrix)

    def build(self):
        """
        create the whole rig of this limb
        :return:
        :rtype:
        """
        self._pre_build()

        self._create_groups()
        self._create_tip_joint()
        for ik in (False, True):
            self._create_kinematics_joints(ik=ik)
        # self._create_foot_ik_controller()
        self._create_ik_handle()
        self._create_reverse_ik_tip_anim()
        self._blend_joint_chains()
        self._parent_followers_ik_handles()
        # self._create_children_controllers_anchor()

        self._post_build()
