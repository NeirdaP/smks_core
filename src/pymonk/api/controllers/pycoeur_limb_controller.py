
from smks_core.src.logging import LOGGER
from smks_core.src.maya.animation.pymel import reset_items_attrs
from smks_core.src.maya.facades.maya_view_facade import MayaViewFacade
from smks_core.src.maya.pymel_scene import select_items
from smks_core.src.pymonk.api.facades.pymonk_facade import PymonkFacade
from smks_core.src.pymonk.api.controllers.pymonk_switch_kinematics import (
    SwitchKinematics)

from smks_core.src.pymonk.core.maya.maya_limbs.maya_limb import MayaLimb
from smks_core.src.python.object_types import check_type


class PycoeurLimbController:
    """
    Limb actions
    """
    def __init__(self, limb: MayaLimb):
        super().__init__()
        check_type(limb, MayaLimb)
        LOGGER.info(f'Initializing PycoeurLimbController with limb: {limb}')
        self._limb = limb

        # self._facade = PymonkFacade()
        self._facade = MayaViewFacade()
        self._switcher = SwitchKinematics(self.limb)

    @property
    def limb(self):
        return self._limb

    @property
    def facade(self) -> MayaViewFacade:
        return self._facade

    @property
    def switcher(self):
        return self._switcher

    def message(self, message: str):
        return self._facade.message(message)

    def select_all(self):
        """
        Select all limb's controllers
        """
        all_limb_controllers = self.limb.anims
        select_items(all_limb_controllers)
        self.message(f'Selected {len(all_limb_controllers)} animation '
                     f'controllers.')

    def select_limb(self):
        """
        Select the limb itself.
        :return:
        """
        limb_model = self.limb.model
        select_items((limb_model,))
        self.message(f'Selected limb model: {limb_model}.')

    def ik(self):
        """
        Set limb to ik mode
        """
        LOGGER.info(f'self.switcher.ik_leader: {self.switcher.ik_leader}')
        switcher = SwitchKinematics(self.limb)
        LOGGER.info(f'switcher.ik_leader: {switcher.ik_leader}')

        self.message(switcher.set_ik_mode())

    def fk(self):
        """
        Set limb to fk mode
        """
        LOGGER.info(f'self.switcher.ik_leader: {self.switcher.ik_leader}')
        switcher = SwitchKinematics(self.limb)
        LOGGER.info(f'switcher.limb: {switcher.ik_leader}')
        self.message(switcher.set_fk_mode())

    def reset(self):
        """
        Reset the limb's controllers
        """
        all_limb_controllers = self.limb.anims
        label = self.limb.unique_label
        reset_items_attrs(all_limb_controllers)
        self.message(f'Reset {all_limb_controllers} controllers from {label}.')
