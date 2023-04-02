import pymel.core as pm
from smks_core.logging import LOGGER
from smks_core.rigging.pymonk.maya_limb.builders.mod_builders\
    .abstract_mod_builder import AbstractModBuilder


class AbstractRigBuilder(AbstractModBuilder):
    def __init__(self, pymel_limb, limb_settings):
        super(AbstractRigBuilder, self).__init__(pymel_limb, limb_settings)

    @staticmethod
    def get_limb_extended_skin_joints(limb):
        """
        Return an extended list of skin_joints with tip_joint (if
        any) as
        last element of the list even though it's not a skin_joint
        strictly
        speaking.
        :return: (self.skin_joints + self.tip_joint)
        :rtype: list
        """
        LOGGER.info(f'Getting limb {limb}\'s extended_skin_joints...')
        extended_skin_joints = list(limb.get_skin_joints())
        try:
            if limb.get_tip_joint():
                extended_skin_joints.append(limb.get_tip_joint())
            else:
                raise ValueError(f'Expected a tip_joint from limb {limb}, '
                                 f'got {limb.get_tip_joint()}.')
        except (pm.MayaAttributeError, AttributeError, IndexError) as e:
            LOGGER.warning(str(e))
        LOGGER.info(f'{limb} extended_skin_joints: {extended_skin_joints}')
        return extended_skin_joints

    def _get_best_joint_parent(self, ik=False):
        """
        Return the best suitable joint parent from parent_pymel_limb.
        :param ik:
        :type ik:
        :return:
        :rtype:
        """
        try:
            parent_pymel_limb = self.parent_pymel_limb
        except Exception as e:
            LOGGER.wanring(str(e))
            return self.global_skin_grp
        try:
            if ik:
                return parent_pymel_limb.get_ik_joints()[-1]
            return parent_pymel_limb.get_fk_joints()[-1]
        except pm.MayaAttributeError as e:
            LOGGER.warning(f'{str(e)}. Returning last extended_skin_joint '
                           f'instead...')
        try:
            last_extended_joints = self.get_limb_extended_skin_joints(
                parent_pymel_limb)[-1]
            if last_extended_joints:
                return last_extended_joints
        except IndexError as e:
            LOGGER.warning(f'{str(e)}. Returning global_skin_grp instead.')
        return self.global_skin_grp

    def _get_first_controller_parent(self):
        """
        Return the best suitable parent for base controller
        :return: best suitable parent for base controller
        :rtype: pm.nt.Transform
        """
        parent_pymel_limb = self.parent_pymel_limb
        if parent_pymel_limb is None:
            return self.global_anim_grp
        elif not self.parent_controllers:
            # self.init_anim_grp()
            return self.global_anim_grp
        else:
            best_fk_parent = parent_pymel_limb.get_best_fk_controller_parent()
            if best_fk_parent:
                return parent_pymel_limb.get_best_fk_controller_parent()
        return self.global_anim_grp
