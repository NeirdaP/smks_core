import pymel.core as pm

from smks_core.logging import LOGGER

from smks_core.rigging.pymonk.builders.rig_builders.ik_rig_builder import (
    IkRigBuilder)
from smks_core.rigging.pymonk.limbs.maya_limbs.model.model_attributes import (
    AttributesEnum as Ae)
from smks_core.utils.maya.constraint import get_weight_alias_list


class AutoAimIkChainPostRigBuilder(IkRigBuilder):
    """
    Post Rig Builder (should always be run after the common rig builders.)
    """
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    @property
    def ik_offset_anim(self):
        return self.get_element(Ae.IK_OFFSET_ANIM)

    @property
    def aim_ancestor_type(self):
        """

        Returns (str): limb type to be searched in the parents to get the
        auto aim limb.

        """
        raise NotImplementedError('Please implement first')

    def _get_hip_ik_joint(self, limb_type):
        """
        Get the hip limb through the filter_limb method, and returns its
        first ik anim controller.
        :return:
        """
        filtered_limbs = self.filter_limbs(limb_type=self.aim_ancestor_type,
                                           side=self.side,
                                           increment=self.increment)
        assert len(filtered_limbs) == 1, ('Expected only 1 head limb, '
                                          f'got: {filtered_limbs}.')
        hip_limb = filtered_limbs[0]
        return hip_limb.ik_joints[0]

    def _add_aim_constraint(self, ancestor, foot_ik_anim):
        """
        Add an aim constraint to align an ancestor limb's IK joint with a foot
        IK anim controller.

        Parameters:
        - ancestor (MayaLimb): The ancestor limb whose IK joint needs alignment.
        - foot_ik_anim (pm.nt.Transform): The foot IK animation target.

        Returns:
        - pm.nt.Attribute: The alias of the weight attribute for the added aim
                           constraint.

        Note:
        This method creates an aim constraint between the IK joint of the
        ancestor limb and the specified foot IK animation target. A locator
        is used to define the up vector for the aim constraint. The method
        returns the alias of the weight attribute associated with the aim
        constraint.

        Raises:
        AssertionError: If the aim constraint does not have exactly one weight
                        attribute (May occur if the target item was already
                        constrained with a constraint of the same type).

        """
        ancestor_ik_joints = self._get_limb_ik_joints(ancestor)
        ancestor_ik_joint = ancestor_ik_joints[0]
        ancestor_parent_joint = ancestor_ik_joint.getParent()
        matrix = pm.xform(ancestor_ik_joint, q=True, ws=True, matrix=True)
        LOGGER.info(f'ancestor_ik_joint: {ancestor_ik_joint}')
        up_loc = self._create_locator(f'{ancestor.type}_aim_up',
                                      parent=ancestor_parent_joint,
                                      matrix=matrix)
        self._offset_item_along_axis(up_loc, self.up_vector, ancestor.length)
        aim_const = pm.aimConstraint(foot_ik_anim, ancestor_ik_joint,
                                     o=(0, 0, 0), w=0,
                                     aimVector=self.aim_vector,
                                     upVector=self.up_vector,
                                     worldUpType='object', worldUpObject=up_loc)
        constraint_weights = get_weight_alias_list(aim_const)
        weights_amount = len(constraint_weights)
        assert weights_amount == 1, (f'Expected a single weight constraint, '
                                     f'got: {weights_amount}: '
                                     f'{constraint_weights}.')
        return constraint_weights[0]

    def build(self):
        ik_anim = self.ik_offset_anim
        LOGGER.info(f'ik_anim: {ik_anim}')

        ancestor_type = self.aim_ancestor_type
        ancestor = self.get_ancestor_of_type(ancestor_type, recursive=True)
        LOGGER.info(f'ancestor: {ancestor}')

        blend_attr = self._get_constraint_weight_attr(self.switch_anim,
                                                      ancestor_type)
        aim_const_weight = self._add_aim_constraint(ancestor, ik_anim)
        pm.connectAttr(blend_attr, aim_const_weight)
