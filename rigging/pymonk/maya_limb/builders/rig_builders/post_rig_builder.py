import pymel.core as pm
from smks_core.rigging.pymonk.maya_limb.builders.rig_builders.base_rig_builder \
    import BaseRigBuilder


class PostRigBuilder(BaseRigBuilder):
    """
    RigBuilder that should be ran last, after every other builder.
    """
    def __init__(self, pymel_limb, limb_settings):
        super(PostRigBuilder, self).__init__(pymel_limb, limb_settings)

    def build(self):
        self._pre_build()
        self._parent_children_elements()
        self._post_build()

    def delete(self):
        pass
