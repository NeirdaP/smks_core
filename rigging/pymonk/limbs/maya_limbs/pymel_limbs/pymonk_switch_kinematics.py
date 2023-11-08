import pymel.core as pm

from smks_core.exceptions import KinematicsSettingsError
from smks_core.logging import LOGGER
from smks_core.rigging.pymonk.builders.rig_builders.ik_rig_builder import \
    IkRigBuilder
from smks_core.rigging.pymonk.limbs.maya_limbs.maya_limb import MayaLimb
from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.pymel_limb_controller import \
    PymelLimbController
from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.pymel_limb_attributes \
    import AttributesEnum
from smks_core.rigging.switch_kinematics import snap_item
from smks_core.rigging.switch_kinematics import set_value
from smks_core.rigging.pymonk.settings.pymonk_enum import PymonkEnum


class NoSwitchError(Exception):
    def __init__(self, message):
        super(NoSwitchError, self).__init__(message)


class SwitchKinematics(object):
    def __init__(self, limb):
        super().__init__()
        self._ik_leader = limb.ik_leader

    @property
    def ik_leader(self):
        return self._ik_leader

    @classmethod
    def set_fk_mode_recursive(cls, limb):
        fk = limb.fk
        if fk:
            return f'{limb.label} is already in fk mode.'
        ik_joints = limb.ik_joints
        fk_anims = limb.fk_anims
        for fk_anim, ik_joint in zip(fk_anims, ik_joints):
            snap_item(fk_anim, ik_joint)
        for child in limb.children:
            cls.set_fk_mode_recursive(child)

    @staticmethod
    def snap_if_exist(item_to_snap, snap_target):
        try:
            snap_item(item_to_snap, snap_target)
        except AssertionError as e:
            LOGGER.warning(str(e))

    @classmethod
    def set_ik_mode_recursive(cls, limb):

        item_to_snap = limb.ik_base_anim
        snap_target = limb.ik_base_snap
        if not snap_target:
            snap_target = limb.fk_anims[0]
        cls.snap_if_exist(item_to_snap, snap_target)

        cls.snap_if_exist(limb.ik_pv, limb.fk_pv)

        for child in limb.children:
            cls.set_ik_mode_recursive(child)

    def set_fk_mode(self):
        ik_leader = self.ik_leader
        LOGGER.info(f'ik_leader: {ik_leader}')
        fk = ik_leader.fk
        if fk:
            return f'{ik_leader.label} is already in fk mode.'

        self.set_fk_mode_recursive(ik_leader)
        ik_leader.fk = True
        return f'{ik_leader.label} is now in fk mode.'

    def set_ik_mode(self):
        ik_leader = self.ik_leader
        ik = ik_leader.ik
        if ik:
            return f'{ik_leader.label} is already in ik mode.'
        self.set_ik_mode_recursive(ik_leader)
        ik_leader.ik = True
        return f'{ik_leader.label} is now in ik mode.'
