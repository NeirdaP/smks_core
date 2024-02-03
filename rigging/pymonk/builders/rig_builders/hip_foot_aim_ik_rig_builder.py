import pymel.core as pm

from smks_core.logging import LOGGER

from smks_core.rigging.pymonk.builders.rig_builders.ik_rig_builder import (
    IkRigBuilder)
from smks_core.rigging.pymonk.limbs.maya_limbs.model.model_attributes import (
    AttributesEnum as Ae)
from smks_core.rigging.pymonk.settings.pymonk_enum import PymonkEnum


class HipFootAimIkRigBuilder(IkRigBuilder):
    """

    """

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def _get_hip_ik_joint(self):
        """
        Get the hip limb through the filter_limb method, and returns its
        first ik anim controller.
        :return:
        """
        filtered_limbs = self.filter_limbs(limb_type=PymonkEnum.HIP,
                                           side=self.side,
                                           increment=self.increment)
        assert len(filtered_limbs) == 1, ('Expected only 1 head limb, '
                                          f'got: {filtered_limbs}.')
        hip_limb = filtered_limbs[0]
        return hip_limb.ik_joints[0]

    def get_parent_of_type(self, limb_type, recursive=False):
        """
        Return item connected into given pymel_limbs's switch_anim, or
        recursively returns parent limbs' switch_anim.

        :param limb_type: limb type name ('arm', 'leg', 'hip', etc...).
        :type limb_type: float
        :param recursive: set to True if you want to return the first
        pymel_limbs with a switch_anim instead of the switch_anim itself.
        :type recursive: bool
        :return: switch anim controller
        :rtype: pm.nt.Transform
        """
        if self.is_root:
            return None

        parent = self.parent
        if parent.type == limb_type:
            return parent

        if recursive:
            return parent.get_parent_of_type(limb_type, recursive=recursive)
        return None

    @property
    def ik_offset_anim(self):
        return self.get_element(Ae.IK_OFFSET_ANIM)

    def build(self):

        # self._blend_joint_chains()

        foot_ik_anim = self.ik_offset_anim
        LOGGER.info(f'foot_ik_anim: {foot_ik_anim}')

        hip_parent = self.get_parent_of_type(PymonkEnum.HIP, recursive=True)
        LOGGER.info(f'hip_parent: {hip_parent}')
        LOGGER.info(f'hip_parent.skin_joints: {hip_parent.skin_joints}')
        hip_ik_joints = hip_parent.ik_joints
        assert hip_ik_joints, (f'Expected ik_joint, got: {hip_ik_joints}, '
                               f'please make sure to activate the add_ik mode '
                               f'on the Hip first.')
        hip_ik_joint = hip_ik_joints[0]
        pelvis_joint = hip_ik_joint.getParent()
        matrix = pm.xform(hip_ik_joint, q=True, ws=True, matrix=True)
        LOGGER.info(f'hip_ik_joint: {hip_ik_joint}')
        up_loc = self._create_locator('hip_aim_up',
                                      parent=pelvis_joint, matrix=matrix)
        self._offset_item_along_axis(up_loc, self.up_vector, hip_parent.length)
        pm.aimConstraint(foot_ik_anim, hip_ik_joint, o=(0, 0, 0), w=0,
                         aimVector=self.aim_vector, upVector=self.up_vector,
                         worldUpType='object', worldUpObject=up_loc)
