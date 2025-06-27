from maya import cmds

from smks_core.src.logging.singletons import LOGGER
from smks_core.src.maya.decorators import undoable

from smks_core.src.pymonk.core.maya.limb_part_tools.anims.get import (
    get_ik_leader_recursive)
from smks_core.src.pymonk.core.maya.limb_part_tools.anims.utils import (
    set_limb_ik_mode, disable_auto_orient, set_limb_fk_mode)
from smks_core.src.pymonk.core.maya.maya_limbs.maya_limb import MayaLimb


class SwitchKinematics:
    def __init__(self, limb: MayaLimb):
        self._ik_leader = get_ik_leader_recursive(limb)
        self._label = self.ik_leader.unique_label
        self._current_time = cmds.currentTime(q=True)

    # region Properties
    @property
    def ik_leader(self):
        LOGGER.info(f'self._ik_leader: {self._ik_leader}')
        return self._ik_leader

    @property
    def label(self):
        return self._label

    @property
    def fk(self):
        return self.ik_leader.fk

    @property
    def ik(self):
        return self.ik_leader.ik

    @property
    def current_time(self):
        return self._current_time
    # endregion

    # region Public Methods
    @undoable
    def set_fk_mode(self):
        if self.fk:
            return f'{self.label} is already in fk mode.'

        set_limb_fk_mode(self.ik_leader, recursive=True)

        self._set_ik_state(False)

        return f'{self.label} is now in fk mode.'

    @undoable
    def set_ik_mode(self):
        if self.ik:
            return f'{self.label} is already in ik mode.'

        disable_auto_orient(self.ik_leader, time=self.current_time,
                            recursive=True)

        set_limb_ik_mode(self.ik_leader, recursive=True)

        self._set_ik_state(True)

        return f'{self.label} is now in ik mode.'
    # endregion

    # region Private Method
    def _set_key(self, attribute: str, value, time=None):
        if time is None:
            time = self.current_time
        else:
            raise NotImplementedError('PLease implement time override option.')
        cmds.setKeyframe(attribute, t=(time, time), value=value)
        cmds.dgdirty(attribute)

    def _set_ik_state(self, state: bool):
        ik_leader = self.ik_leader
        ik_leader.ik = state
        # ik_leader.fk = True  # attribute is connected and cannot be set.
        ik_anim_attr = str(ik_leader.ik_anim_attr)
        self._set_key(ik_anim_attr, value=int(state))
    # endregion
