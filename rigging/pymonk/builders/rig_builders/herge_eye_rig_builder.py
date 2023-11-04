from smks_core.logging import LOGGER
from smks_core.rigging.pymonk.builders.rig_builders.fk_rig_builder import \
    FkRigBuilder


class HergeEyeRigBuilder(FkRigBuilder):
    def __init__(self, pymel_limb, limb_settings):
        super().__init__(pymel_limb, limb_settings)

    def build(self):
        super().build()
