from smks_core.src.logging.singletons import LOGGER
from smks_core.src.maya.nodes.attributes.get.cmds import (
    get_transform_rotate_order)
from smks_core.src.maya.nodes.xforms.cmds import get_world_matrix
from smks_core.src.pymonk.core.maya.builders.rig_builders.\
    single_ik_rig_builder import SingleIkRigBuilder


class ClavicleIkRigBuilder(SingleIkRigBuilder):

    def _create_kinematics_joints(self, ik: bool=False,
                                  inverse_scale: bool=True):
        """
        Create both ik and fk joint chains base on skin_joints and also
        tip_guide's position.
        Args:
            ik: True for creating ik joint chain, False for fk joint chain.
        """
        parent = self._get_joint_parent(ik)
        for i, joint in enumerate(self.limb.extended_skin_joints):
            LOGGER.info(f'Creating clavicle kinematics joint number {i} with '
                        f'inverse scale: {i != 0}.')
            parent = self._create_kinematics_joint(
                    ik,
                    extra_part=str(i + 1),
                    parent=parent,
                    matrix=get_world_matrix(str(joint)),
                    radius=joint.radius.get(),
                    rotate_order=get_transform_rotate_order(joint),
                    inverse_scale=i != 0)  # False only for first joint
