import pymel.core as pm

from smks_core.src.logging.singletons import LOGGER
from smks_core.src.maya.nodes.dag.checks import is_null
from smks_core.src.maya.nodes.attributes.utils import \
    get_auto_orient_weight_attr

from smks_core.src.pymonk.core.maya.builders.rig_builders.ik_rig_builder import (
    IkRigBuilder)
from smks_core.src.maya.nodes.constraints.get.pymel import get_weight_alias_list
from smks_core.src.pymonk.core.maya.limb_tools import get_ancestor_of_type
from smks_core.src.pymonk.core.maya.maya_limb_models.utils import (
    filter_limb_models)
from smks_core.src.pymonk.core.maya.maya_limbs.maya_limb import MayaLimb
from smks_core.src.pymonk.core.maya.limb_type_tools import get_maya_limb_from_model


class AutoAimIkChainPostRigBuilder(IkRigBuilder):
    """
    Post Rig Builder (should always be run after the common rig builders.)
    """
    # @property
    # def ik_anim(self):
    #     return self.limb.element.get(Ae.IK_ANIM)

    @property
    def aim_ancestor_type(self):
        """
        Returns (str): limb type to be searched in the parents to get the
        auto aim limb.

        """
        raise NotImplementedError('Please implement first')

    @property
    def aim_ancestor_target_type(self):
        """
        Returns (str): limb type to be searched in the parents to get the
        auto aim limb.

        """
        raise NotImplementedError('Please implement first')

    def _get_hip_ik_joint(self) -> pm.nt.Joint:
        """
        Get the hip limb through the filter_limb method, and returns its
        first ik anim controller.
        Returns:
            first ik anim controller from hip limb.
        """
        filtered_limb_models = filter_limb_models(
                build_type=self.aim_ancestor_type)
        assert len(filtered_limb_models) == 1, ('Expected only 1 head '
                                                'limb_model, got: '
                                                f'{filtered_limb_models}.')
        hip_limb_model = filtered_limb_models[0]
        hip_limb = get_maya_limb_from_model(hip_limb_model)
        return hip_limb.ik_joints[0]

    def _blend_constraint_weights(self, constraint):
        """
        Blend the weights of a specified constraint.

        This method takes a constraint and blends the weights associated with
        it.
        The constraint is expected to have exactly two weights, and their
        connection is modified by reversing the leader attribute and connecting
        it to the follower attribute.

        Parameters:
        - constraint (pm.nt.Constraint): The constraint to be processed.

        Returns:
            pm.nt.Attribute: The leader attribute after blending.
        """
        constraint_weights = get_weight_alias_list(constraint)
        weights_amount = len(constraint_weights)
        assert weights_amount == 2, (f'Expected a 2 weights constraint, '
                                     f'got: {weights_amount}: '
                                     f'{constraint_weights}.')
        blend_leader_attr, blend_follower_attr = constraint_weights
        reversed_leader_attr = self._get_reversed_attr(blend_leader_attr)
        pm.connectAttr(reversed_leader_attr, blend_follower_attr)
        return blend_leader_attr

    def _add_aim_constraint(self, ancestor: MayaLimb,
                            foot_ik_anim: pm.nt.Transform,
                            blend_attr: pm.Attribute):
        """
        Add an aim constraint to align an ancestor limb's IK joint with a foot
        IK anim controller.

        Parameters:
        - ancestor (MayaLimb): The ancestor limb whose IK joint needs
        alignment.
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
        ancestor_ik_joints = ancestor.ik_joints
        ancestor_ik_joint = ancestor_ik_joints[0]

        radius = ancestor_ik_joint.radius.get()

        ancestor_parent_joint = ancestor_ik_joint.getParent()
        ancestor_ik_base_anim = ancestor.ik_base_anim
        ancestor_ik_base_anim_null = ancestor_ik_base_anim.getParent()
        is_null(f'{ancestor_ik_base_anim_null}')
        name = ancestor.unique_label

        matrix = pm.xform(ancestor_ik_joint, q=True, ws=True, matrix=True)
        connected_null = self._create_null(f'{name}_ik_connected',
                                           parent=ancestor_ik_base_anim_null,
                                           matrix=matrix)
        pm.parent(ancestor_ik_base_anim, connected_null)

        kwargs = {'parent': ancestor_parent_joint, 'matrix': matrix}
        _type = ancestor.type
        up_loc = self._create_locator(f'{_type}_aim_up', **kwargs)

        kwargs['radius'] = radius
        aim_jnt = self._create_base_joint(f'{_type}_aim', **kwargs)
        offset_jnt = self._create_base_joint(f'{_type}_aim_offset', **kwargs)
        zero_jnt = self._create_base_joint(f'{_type}_aim_zero', **kwargs)

        self._offset_item_along_axis(up_loc, self.limb.up_vector,
                                     ancestor.length)

        pm.aimConstraint(foot_ik_anim, aim_jnt,
                         o=(0, 0, 0),
                         w=1,
                         aimVector=self.limb.aim_vector,
                         upVector=self.limb.up_vector,
                         worldUpType='object', worldUpObject=up_loc)


        blended_rot = self._get_blended_double3_attr(offset_jnt, zero_jnt, 'r',
                                                     blend_attr)
        pm.connectAttr(blended_rot, connected_null.r)

        pm.orientConstraint(aim_jnt, offset_jnt, mo=True)
        pm.orientConstraint(ancestor_ik_base_anim, ancestor_ik_joint)

    def build(self):
        ik_anim = self.limb.ik_anims[0]
        LOGGER.info(f'ik_anim: {ik_anim}')

        ik_offset_anim = self.limb.ik_offset_anim
        LOGGER.info(f'ik_offset_anim: {ik_offset_anim}')

        ancestor_type = self.aim_ancestor_type
        ancestor = get_ancestor_of_type(self.limb, ancestor_type,
                                             recursive=True)
        LOGGER.info(f'ancestor: {ancestor}')

        blend_attr = get_auto_orient_weight_attr(ik_anim, ancestor_type)
        self._add_aim_constraint(ancestor, ik_offset_anim, blend_attr)
        # pm.connectAttr(blend_attr, aim_const_weight)
