import pymel.core as pm

from smks_core.logging import LOGGER

from smks_core.rigging.pymonk.builders.rig_builders.skin_rig_builder import (
    SkinRigBuilder)
from smks_core.rigging.pymonk.settings.pymonk_enum import PymonkEnum


class SpineSkinRigBuilder(SkinRigBuilder):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def _get_pelvis_limb(self):
        pelvis_limbs = self.filter_limbs(limb_type=PymonkEnum.PELVIS)
        amount = len(pelvis_limbs)
        assert amount == 1, (f'Expected only 1 pelvis limb, got {amount}: '
                             f'{pelvis_limbs}.')
        return pelvis_limbs[0]

    def _get_fk_anims(self):
        """
        Replace first spine fk anim by first pelvis fk anim to let the spine
        ribbon be controller by the pelvis fk anim.
        """
        fk_anims = self.fk_anims
        pelvis_limb = self._get_pelvis_limb()
        LOGGER.info(f'pelvis_limb: {pelvis_limb}')

        fk_anims[0] = pelvis_limb.fk_anims[0]
        LOGGER.info(f'fk_anims[0]: {fk_anims[0]}')
        return fk_anims

    def build(self):
        super().build()
        pelvis = self._get_pelvis_limb()
        pm.parent(self.fk_anims[0], pelvis.fk_anims[0])
