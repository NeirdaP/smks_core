import pymel.core as pm

from smks_core.src.logging.singletons import LOGGER
from smks_core.src.maya.nodes.dag.checks import is_null
from smks_core.src.pymonk.core.maya.builders.decorators import log_build

from smks_core.src.pymonk.core.maya.builders.rig_builders.skin_rig_builder\
    import SkinRigBuilder
from smks_core.src.pymonk.core.maya.limb_tools import get_pelvis_limb


class SpineSkinRigBuilder(SkinRigBuilder):
    def __init__(self, limb):
        super().__init__(limb)
        self._pelvis = get_pelvis_limb()

    # Public property
    @property
    def pelvis(self):
        return self._pelvis

    # Public instance methods
    @log_build
    def build(self):
        super().build()
        pelvis = get_pelvis_limb()
        spine_0_anim = self.limb.fk_anims[0]
        spine_0_anim_null = spine_0_anim.getParent()
        is_null(f'{spine_0_anim_null}')
        pm.parent(spine_0_anim_null, pelvis.fk_anims[0])

    # Private instance methods
    def _get_fk_anims(self):
        """
        Replace first spine fk anim by first pelvis fk anim to let the spine
        ribbon be controller by the pelvis fk anim.
        """
        fk_anims = self.limb.fk_anims

        LOGGER.info(f'self.pelvis: {self.pelvis}')

        fk_anims[0] = self.pelvis.fk_anims[0]
        LOGGER.info(f'fk_anims[0]: {fk_anims[0]}')
        return fk_anims
