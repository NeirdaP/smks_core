import pymel.core as pm

from smks_core.logging import LOGGER

from smks_core.maya.rigging.pymonk.builders.rig_builders.skin_rig_builder import (
    SkinRigBuilder)


class HeadSkinRigBuilder(SkinRigBuilder):
    """
    Rig builder that connects fk controllers either to their corresponding
    skin_joint (if not already receiving connections), or to their
    corresponding fk_joint (in case any other rig like IK rig would have been
    built).
    """
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    @staticmethod
    def _constrain_transforms(leader, follower):
        LOGGER.info(f'Creating parent constraint from leader: {leader}, '
                    f'to follower: {follower}')
        pm.parentConstraint(leader, follower)

        # pm.scaleConstraint(leader,follower)
        # pm.connectAttr(leader.sx, follower.sx)
        # pm.connectAttr(leader.sy, follower.sy)
        # pm.connectAttr(leader.sz, follower.sz)

    def build(self):
        super().build()
        self._create_children_anims_anchor()
