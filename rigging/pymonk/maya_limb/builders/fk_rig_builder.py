import pymel.core as pm

from smks_core.logging import LOGGER

from smks_core.rigging.pymonk.pymonk_enum import PymonkEnum
from smks_core.rigging.pymonk.maya_limb.pymel_limb_attributes \
    import AttributesEnum

from smks_core.rigging.pymonk.maya_limb.builders.base_rig_builder import \
    BaseRigBuilder


class FkRigBuilder(BaseRigBuilder):
    def __init__(self, pymel_limb, limb_settings):
        super(FkRigBuilder, self).__init__(pymel_limb, limb_settings)

    def _create_rig(self):
        """
        create the whole rig of this limb
        """
        if self.limb_type not in (PymonkEnum.ROOT, PymonkEnum.SOLE):
            self._create_joints()
            if self.limb_type != PymonkEnum.TOES and self.ik_fk == 0:
                self._create_controllers()

    def create(self):
        LOGGER.info('Rigging Fk...')
        self._create_rig()
