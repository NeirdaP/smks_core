from smks_core.logging import LOGGER

from smks_core.rigging.pymonk.maya_limb.builders.rig_builders.base_rig_builder import \
    BaseRigBuilder


class FkRigBuilder(BaseRigBuilder):
    """
    Rig builder that creates basic skin joints and controllers based on guides
    joints.
    """
    def __init__(self, pymel_limb, limb_settings):
        super(FkRigBuilder, self).__init__(pymel_limb, limb_settings)

    def build(self):
        self._pre_build()
        self._create_groups()
        self._create_skin_joints()
        self._create_controllers()
        self._create_anim_set()
        self._post_build()

    def delete(self):
        pass
