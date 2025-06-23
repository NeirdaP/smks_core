from smks_core.src.pymonk.core.maya.builders.rig_builders.\
    fk_stretch_rig_builder import FkStretchRigBuilder


class HeadFkStretchRigBuilder(FkStretchRigBuilder):
    @property
    def anim_anchor_source_joint(self):
        """
        Head should better return the last effective_fk_joint
        (head_stretch_skin) instead of the tip joint for better result,
        such as global squash and stretch scaling of the entire face joints
        and controllers.
        Returns:
            Last effective fk joint. Supposedly the stretch skin joint.
        """
        return self.effective_fk_joints[-1]
