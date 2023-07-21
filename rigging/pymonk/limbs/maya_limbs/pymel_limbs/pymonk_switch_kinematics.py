import pymel.core as pm
from smks_core.logging import LOGGER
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


class SwitchKinematics(PymelLimbController):
    def __init__(self, item):
        super(SwitchKinematics, self).__init__()
        self._item = item
        self._pymel_limb = self.get_pymel_limb_from_element(self.item)
        self._limb_type = self.pymel_limb.otherType.get()

    @property
    def item(self):
        return self._item

    @property
    def pymel_limb(self):
        return self._pymel_limb

    @property
    def limb_type(self):
        return self._limb_type

    def get_switch_anim(self, item):
        if pm.hasAttr(item, 'ik'):
            return item
        else:
            if item.startswith('r_'):
                attr = AttributesEnum.CONTROLLERS_MIRROR
            else:
                attr = AttributesEnum.CONTROLLERS
            # limbs = pm.listConnections(
            #     f'{item}.{AttributesEnum.LIMB_PART_TYPE}', d=False, s=True)[0]
            # pymel_limbs = PymelLimb(limbs)
            if self.limb_type == PymonkEnum.SOLE:
                leg = self.pymel_limb.get_parent().get_parent().get_parent()
                ik_switch = leg.get_connected_element(AttributesEnum.IK_SWITCH)
                if not ik_switch:
                    raise NoSwitchError(f'Expected a Leg PymelLimb with an '
                                        f'ik_fk attribute, got {leg}.')
                switch_ctrl = pm.listConnections(f'{leg}.{attr}')[0]
            else:
                ik_switch = self.pymel_limb.get_connected_element(
                    AttributesEnum.IK_SWITCH)
                if not ik_switch:
                    raise NoSwitchError(f'Expected a PymelLimb with an '
                                        f'ik_fk attribute, got '
                                        f'{self.pymel_limb}.')
                switch_ctrl = pm.listConnections(f'{self.pymel_limb}.{attr}')[0]
            return switch_ctrl

    @staticmethod
    def get_sole(leg_limb):
        foot = pm.listConnections(f'{leg_limb}.{AttributesEnum.IK}', t='joint')
        if len(foot):
            toe = pm.listConnections(f'{foot[0]}.{AttributesEnum.IK}',
                                     t='joint')
            if len(toe):
                sole = pm.listConnections(f'{toe[0]}.{AttributesEnum.IK}',
                                          t='joint')
                if len(sole):
                    return sole[0]

    @staticmethod
    def match_fk_to_ik_toe(limb, is_mirror=False):
        LOGGER.info('match_fk_to_ik_toe()')
        if is_mirror:
            ik_toe_jnt = limb.get_ik_joints_mirror()[1]
            fk_ctrl = limb.get_fk_controllers_mirror()[0]
        else:
            ik_toe_jnt = limb.get_ik_joints()[1]
            fk_ctrl = limb.get_fk_anims()[0]
        snap_item(fk_ctrl, ik_toe_jnt)

    @staticmethod
    def match_ik_to_fk_toe(limb, is_mirror=False):
        if is_mirror:
            ik_ctrl = limb.get_ik_controllers_mirror()[0]
        else:
            ik_ctrl = limb.get_ik_anims()[0]
        LOGGER.info('match_fk_to_ik_toe()')
        attrs = ['foot_roll', 'move_heel', 'tip_toe', 'toe_flex', 'toe_bend',
                 'toe_twist', 'swing', 'bank']
        changed_attrs = []
        for attr in attrs:
            attr = pm.Attribute(f'{ik_ctrl}.{attr}')
            if attr.get() != 0:
                changed_attrs.append(attr)

        if len(changed_attrs):
            message = "Some values have been detected on following attributes:"

            for attr in changed_attrs:
                message += f'\n    - {attr}'

            message += (
                '\n\nYou should reset them before performing ik/fk snap to '
                'avoid unpredictable results.\nDo you want to reset them now?')

            reset = 'Reset Values'
            abort = 'Abort Snap'
            ignore = 'Ignore and Snap'
            user_choice = pm.confirmDialog(
                title='Warning', message=message,
                button=[reset, abort, ignore],
                defaultButton=abort, cancelButton=abort, dismissString=abort)

            if user_choice == reset:
                print('Resetting values...')
                for attr in changed_attrs:
                    pm.setAttr(f'{ik_ctrl}.{attr}', 0)
            elif user_choice == abort:
                raise RuntimeError('Snap Aborted by user')

    def match_fk_to_ik(self, limb, is_mirror=False):
        LOGGER.info('match_fk_to_ik')
        sole_limb = self.get_sole(limb)
        if is_mirror:
            ik_jnts = limb.get_ik_joints_mirror()
            fk_ctrls = limb.get_fk_controllers_mirror()
        else:
            ik_jnts = limb.get_ik_joints()
            fk_ctrls = limb.get_fk_anims()
        for i in range(0, len(ik_jnts)):
            snap_item(fk_ctrls[i], ik_jnts[i])
        if sole_limb is not None:
            self.match_fk_to_ik_toe(sole_limb, is_mirror)

    def match_ik_to_fk(self, limb, is_mirror=False):
        LOGGER.info('match_ik_to_fk')
        sole_limb = self.get_sole(limb)
        if is_mirror:
            ik_pv = limb.get_ik_controllers_mirror()[0]
            if sole_limb is not None:
                ik_ctrl = sole_limb.get_ik_controllers_mirror()[0]
            else:
                ik_ctrl = limb.get_ik_controllers_mirror()[-1]
            fk_pv = limb.get_ik_snap_mirror()[0]
            ik_snap = limb.get_ik_snap_mirror()[-1]
        else:
            ik_pv = limb.get_ik_anims()[0]
            if sole_limb is not None:
                ik_ctrl = sole_limb.get_ik_anims()[0]
            else:
                ik_ctrl = limb.get_ik_anims()[-1]
            fk_pv = limb.get_ik_snap()[0]
            ik_snap = limb.get_ik_snap()[-1]
        if sole_limb is not None:
            self.match_ik_to_fk_toe(sole_limb, is_mirror)
        snap_item(ik_pv, fk_pv)
        snap_item(ik_ctrl, ik_snap)

    def switch_kinematics(self, switch_anim):
        # get switch attr
        switch_attr = pm.Attribute(f'{switch_anim}.ik')
        LOGGER.info(f'switch_attr : {switch_attr}')
        switch_attr_val = switch_attr.get()

        is_mirror = False
        if switch_anim.startswith('r_'):
            is_mirror = True

        self.get_sole(self.pymel_limb)

        if switch_attr_val == 0:
            self.match_ik_to_fk(self.pymel_limb, is_mirror)
        else:
            self.match_fk_to_ik(self.pymel_limb, is_mirror)
        set_value(switch_attr)

    def switch_kinematics_on_selected(self):
        """
        Switch Kinematics on selection
        """
        selection = pm.ls(sl=True)

        for item in selection:
            switch_anim = self.get_switch_anim(item)
            LOGGER.info(f'switch_anim : {switch_anim}')
            self.switch_kinematics(switch_anim)
