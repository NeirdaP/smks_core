import pymel.core as pm
from maya import cmds
from pymel.core.nodetypes import Transform

from smks_core.src.logging import LOGGER

from smks_core.src.maya.rigging.switch_kinematics import snap_item, snap_ik_tip
from smks_core.src.pymonk.maya.maya_limbs.maya_limb import MayaLimb
from smks_core.src.pymonk.maya.limb_hierarchy_tools import get_children_limbs


class NoSwitchError(Exception):
    def __init__(self, message):
        super().__init__(message)


class SwitchKinematics(object):
    def __init__(self, limb):
        super().__init__()
        self._ik_leader = limb.ik_leader

    @property
    def ik_leader(self):
        return self._ik_leader

    @classmethod
    def set_limb_fk_mode(cls, limb, recursive=False):
        fk = limb.fk
        if fk:
            return f'{limb.unique_label} is already in fk mode.'
        ik_joints = limb.ik_joints
        fk_anims = limb.fk_anims
        for fk_anim, ik_joint in zip(fk_anims, ik_joints):
            snap_item(fk_anim, ik_joint)

        if recursive:
            for child in get_children_limbs(limb):
                cls.set_limb_fk_mode(child, recursive=recursive)

    @staticmethod
    def snap_if_exist(item_to_snap: Transform, snap_target: Transform):
        try:
            snap_item(item_to_snap, snap_target)
        except AssertionError as e:
            LOGGER.warning(str(e))

    @classmethod
    def snap_ik_tip(cls, limb: MayaLimb):
        """
        Get a hand of foot limb among given limb's children, and update its
        length1 and length2 attribute values.
        Args:
            limb:

        Returns:

        """
        LOGGER.info(f'limb.type is: {limb.type}')
        child = limb.get_child_of_types(['hand', 'foot'])
        LOGGER.info(f'Found child of type: {child}')

        for i, fk_anim in enumerate(limb.fk_anims):
            value = cmds.getAttr(f'{fk_anim}.s{child.abs_aim_vector_name}') - 1
            attr = f'{child.ik_base_anim}.length{i + 1}_offset'
            LOGGER.info(f'Setting attr: {attr} to value: {value}')
            cmds.setAttr(attr, value)

        item_to_snap = child.ik_base_anim
        snap_target = child.ik_base_snap
        if not snap_target:
            snap_target = child.fk_anims[0]
        snap_ik_tip(item_to_snap, snap_target)


    @classmethod
    def set_limb_ik_mode(cls, limb: MayaLimb, recursive: bool=False):

        item_to_snap = limb.ik_base_anim
        snap_target = limb.ik_base_snap
        if not snap_target:
            snap_target = limb.fk_anims[0]

        if limb.type in ('arm', 'leg'):
            cls.snap_ik_tip(limb)

        if limb.type not in ('hand', 'foot'):
            cls.snap_if_exist(item_to_snap, snap_target)
            cls.snap_if_exist(limb.ik_pv, limb.fk_pv)

        if recursive:
            for child in get_children_limbs(limb):
                cls.set_limb_ik_mode(child, recursive=recursive)

    @classmethod
    def disable_auto_orient(cls, limb: MayaLimb, recursive: bool=False):
        """
        Disable the auto orient feature to ensure the FK > IK matching is
        accurate. The auto_orient, when enables, induces a bias when
        orienting clavicle, then wrist, since wrist drives the clavicles back.
        Args:
            limb:
            recursive:

        Returns:

        """
        value = 0
        for anim in limb.ik_anims:
            for top_limb in ('clavicle', 'hip'):
                attr_name = f'{anim}.{top_limb}_auto_orient'
                if pm.objExists(attr_name):
                    LOGGER.info(f'Disabling {attr_name}...')
                    attr = pm.PyNode(attr_name)
                    attr.set(value)
                    time = pm.currentTime()
                    pm.setKeyframe(attr, t=(time, time), value=value)
        if recursive:
            for child in get_children_limbs(limb):
                cls.disable_auto_orient(child, recursive=recursive)

    def set_fk_mode(self):
        ik_leader = self.ik_leader
        LOGGER.info(f'ik_leader: {ik_leader}')
        fk = ik_leader.fk
        if fk:
            return f'{ik_leader.unique_label} is already in fk mode.'

        self.set_limb_fk_mode(ik_leader, recursive=True)
        ik_leader.ik = False
        # ik_leader.fk = True  # attribute is connected and cannot be set.
        ik_anim_attr = ik_leader.ik_anim_attr
        current_time = pm.currentTime()
        pm.setKeyframe(ik_anim_attr, t=(current_time, current_time), value=0)
        return f'{ik_leader.unique_label} is now in fk mode.'

    def set_ik_mode(self):
        ik_leader = self.ik_leader
        ik = ik_leader.ik
        if ik:
            return f'{ik_leader.unique_label} is already in ik mode.'
        LOGGER.info(f'self.ik_leader: {self.ik_leader}')

        self.disable_auto_orient(ik_leader, recursive=True)

        self.set_limb_ik_mode(ik_leader, recursive=True)
        ik_leader.ik = True
        ik_anim_attr = ik_leader.ik_anim_attr
        current_time = pm.currentTime()
        pm.setKeyframe(ik_anim_attr,t=(current_time, current_time), value=1)
        return f'{ik_leader.unique_label} is now in ik mode.'
