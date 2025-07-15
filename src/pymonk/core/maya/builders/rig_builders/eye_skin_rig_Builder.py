from smks_core.src.pymonk.core.maya.builders.decorators import log_build

from smks_core.src.pymonk.core.maya.builders.rig_builders.skin_rig_builder\
    import SkinRigBuilder
from smks_core.src.pymonk.core.maya.maya_limbs.maya_eye_limb import MayaEyeLimb


class EyeSkinRigBuilder(SkinRigBuilder):
    def __init__(self, limb: MayaEyeLimb):
        super().__init__(limb)
        self._aim_anim = None
        self._aim_anim_orig_null = None
        self._eyes_anim = None
        self._aim_skin_joint = None

    # region Public Methods
    @log_build
    def build(self):
        # super().build()
        pass
    # endregion
