import smks_core.maya.selection.pymel
from smks_core.logging import LOGGER
from smks_core.maya.animation.pymel import reset_items_attrs
from smks_core.pymonk.controllers._pymonk_sub_controllers_manager import (
    _PymonkSubControllersManager)
from smks_core.pymonk.assets.maya.limbs.extended_maya_limb import (
    ExtendedMayaLimb)
from smks_core.pymonk.controllers.pymonk_switch_kinematics import (
    SwitchKinematics)


class PycoeurLimbController(_PymonkSubControllersManager):
    """
    Limb actions
    """
    def __init__(self, limb):
        super().__init__()
        assert isinstance(limb, ExtendedMayaLimb), f'Expected a limb, got {limb}.'
        LOGGER.info(f'Initializing PycoeurLimbController with limb: {limb}')
        self._limb = limb
        self._switcher = SwitchKinematics(self.limb)

    @property
    def limb(self):
        return self._limb
    @property
    def switcher(self):
        return self._switcher

    def select_all(self):
        """
        Select all limb's controllers
        """
        all_limb_controllers = self.limb.anims
        smks_core.maya.selection.pymel.select_items(all_limb_controllers)
        self.message(f'Selected {len(all_limb_controllers)} animation '
                     f'controllers.')

    def select_limb(self):
        """
        Select the limb itself.
        :return:
        """
        limb_model = self.limb.model
        smks_core.maya.selection.pymel.select_items((limb_model,))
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
