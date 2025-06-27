from smks_core.src.exceptions import RigModeError
from smks_core.src.logging.singletons import LOGGER
from smks_core.src.maya.nodes.attributes.get.cmds import (
    get_transform_rotate_order)
from smks_core.src.maya.nodes.xforms.cmds import get_world_matrix
from smks_core.src.maya.rigging.enums import RigMode
from smks_core.src.pymonk.core.maya.builders.rig_builders.fk_rig_builder\
    import FkRigBuilder


class ClavicleFkRigBuilder(FkRigBuilder):
    """
    Rig builder that creates basic skin joints and controllers based on guides
    joints.
    """
    # def _create_single_sided_skin_joints(self):
    #     parent = None
    #
    #     rig_mode = self.limb.rig_mode
    #     for i, guide_jnt in enumerate(self.limb.guide_joints):
    #         name = str(i + 1)
    #         guide_jnt_str = str(guide_jnt)
    #         matrix = get_world_matrix(guide_jnt_str)
    #         rotate_order = get_transform_rotate_order(guide_jnt_str)
    #         radius = guide_jnt.radius.get()
    #
    #         if self.limb.rig_mode == RigMode.PARENT_CONSTRAINT:
    #             parent = self._get_skin_joint_parent(parent)
    #             LOGGER.info(f'Creating clavicle skin joint number {i} with '
    #                         f'inverse scale: {i != 0}.')
    #             parent = self._create_skin_joint(extra_part=name,
    #                                              radius=radius,
    #                                              parent=parent,
    #                                              matrix=matrix,
    #                                              rotate_order=rotate_order,
    #                                              inverse_scale=i != 0)
    #         elif self.limb.rig_mode == RigMode.CONNECTION:
    #             parent = self._get_remote_skin_joint_parent(parent, i=i)
    #             parent = self._create_remote_skin_joint(
    #                     extra_part=name,
    #                     radius=radius,
    #                     parent=parent,
    #                     matrix=matrix,
    #                     rotate_order=rotate_order,
    #                     inverse_scale=True)
    #         else:
    #             raise RigModeError(f'Unsupported RigMode: {rig_mode}')

    pass