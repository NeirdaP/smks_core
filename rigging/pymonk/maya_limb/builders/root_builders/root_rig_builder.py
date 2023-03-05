from smks_core.logging import LOGGER
from smks_core.rigging.pymonk.maya_limb.builders.base_rig_builder import \
    BaseRigBuilder

from smks_core.rigging.display import set_auto_color


class RootRigBuilder(BaseRigBuilder):
    def __init__(self, pymel_limb, limb_settings):
        super(RootRigBuilder, self).__init__(pymel_limb, limb_settings)

    def create(self):
        self._pre_create()
        self._create_controllers()
        LOGGER.info(f'self.pymel_limb: {self.pymel_limb}')
        controller = self.pymel_limb.get_controllers()
        if controller:
            set_auto_color(controller)
        self._post_create()
