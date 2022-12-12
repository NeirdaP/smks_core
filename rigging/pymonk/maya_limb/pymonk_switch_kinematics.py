import pymel.core as pm
from smks_core.logging import LOGGER
from smks_core.rigging.pymonk.maya_limb.pymel_limb_attributes \
    import AttributesEnum
from smks_core.rigging.pymonk.maya_limb.pymel_limb import PymelLimb
from smks_core.rigging.switch_kinematics import snap_item
from smks_core.rigging.switch_kinematics import set_value
from smks_core.rigging.pymonk.pymonk_enum import PymonkEnum


class NoSwitchError(Exception):
    def __init__(self, message):
        super(NoSwitchError, self).__init__(message)


def get_switch_anim(item):
    if pm.hasAttr(item, 'ik'):
        return item
    else:
        if item.startswith('r_'):
            attr = AttributesEnum.CONTROLLERS_MIRROR
        else:
            attr = AttributesEnum.CONTROLLERS
        limb = pm.listConnections('{}.{}'.format(
            item, AttributesEnum.PYMEL_LIMB_PLUG), d=False, s=True)[0]
        pymel_limb = PymelLimb(limb)
        if pymel_limb.otherType.get() == PymonkEnum.SOLE:
            leg = pymel_limb.get_parent().get_parent().get_parent()
            if not pm.getAttr('{}.{}'.format(leg, AttributesEnum.IK_FK)):
                raise NoSwitchError(
                    'The selected item is not linked'
                    ' to a limb with ik_fk attribute')
            switch_ctrl = pm.listConnections('{}.{}'.format(
                leg, attr))[0]
        else:
            if not pm.getAttr('{}.{}'.format(limb, AttributesEnum.IK_FK)):
                raise NoSwitchError(
                    'The selected item is not linked'
                    ' to a limb with ik_fk attribute')
            switch_ctrl = pm.listConnections('{}.{}'.format(
                limb, attr))[0]
        return switch_ctrl


def get_sole(leg_limb):
    foot = pm.listConnections('{}.{}'.format(leg_limb, AttributesEnum.IK),
                              t='joint')
    if len(foot):
        toe = pm.listConnections('{}.{}'.format(foot[0], AttributesEnum.IK),
                                 t='joint')
        if len(toe):
            sole = pm.listConnections('{}.{}'.format(toe[0], AttributesEnum.IK),
                                      t='joint')
            if len(sole):
                return sole[0]


def match_fk_to_ik_toe(limb, is_mirror=False):
    LOGGER.info('match_fk_to_ik_toe()')
    if is_mirror:
        ik_toe_jnt = limb.get_ik_joints_mirror()[1]
        fk_ctrl = limb.get_fk_controllers_mirror()[0]
    else:
        ik_toe_jnt = limb.get_ik_joints()[1]
        fk_ctrl = limb.get_fk_controllers()[0]
    snap_item(fk_ctrl, ik_toe_jnt)


def match_ik_to_fk_toe(limb, is_mirror=False):
    if is_mirror:
        ik_ctrl = limb.get_ik_controllers_mirror()[0]
    else:
        ik_ctrl = limb.get_ik_controllers()[0]
    LOGGER.info('match_fk_to_ik_toe()')
    attrs = ['foot_roll', 'move_heel', 'tip_toe', 'toe_flex', 'toe_bend',
             'toe_twist', 'swing', 'bank']
    changed_attrs = []
    for attr in attrs:
        if not pm.getAttr('{}.{}'.format(ik_ctrl, attr)) == 0:
            changed_attrs.append(attr)

    if len(changed_attrs):
        message = "Some values have been detected on following attributes:"

        for attr in changed_attrs:
            message += '\n    - {}'.format(attr)

        message += (
            '\n\nYou should reset them before performing ik/fk snap to '
            'avoid unpredictible results.\nDo you want to reset them now?')

        reset = 'Reset Values'
        abort = 'Abort Snap'
        ignore = 'Ignore and Snap'
        user_choice = pm.confirmDialog(
            title='Warning', message=message,
            button=[reset, abort, ignore],
            defaultButton=abort, cancelButton=abort, dismissString=abort)

        if user_choice == reset:
            print('Reseting values...')
            for attr in changed_attrs:
                pm.setAttr('{}.{}'.format(ik_ctrl, attr), 0)
        elif user_choice == abort:
            raise RuntimeError('Snap Aborted by user')


def match_fk_to_ik(limb, is_mirror=False):
    LOGGER.info('match_fk_to_ik')
    sole_limb = get_sole(limb)
    if is_mirror:
        ik_jnts = limb.get_ik_joints_mirror()
        fk_ctrls = limb.get_fk_controllers_mirror()
    else:
        ik_jnts = limb.get_ik_joints()
        fk_ctrls = limb.get_fk_controllers()
    for i in range(0, len(ik_jnts)):
        snap_item(fk_ctrls[i], ik_jnts[i])
    if sole_limb is not None:
        match_fk_to_ik_toe(sole_limb, is_mirror)


def match_ik_to_fk(limb, is_mirror=False):
    LOGGER.info('match_ik_to_fk')
    sole_limb = get_sole(limb)
    if is_mirror:
        ik_pv = limb.get_ik_controllers_mirror()[0]
        if sole_limb is not None:
            ik_ctrl = sole_limb.get_ik_controllers_mirror()[0]
        else:
            ik_ctrl = limb.get_ik_controllers_mirror()[-1]
        fk_pv = limb.get_ik_snap_mirror()[0]
        ik_snap = limb.get_ik_snap_mirror()[-1]
    else:
        ik_pv = limb.get_ik_controllers()[0]
        if sole_limb is not None:
            ik_ctrl = sole_limb.get_ik_controllers()[0]
        else:
            ik_ctrl = limb.get_ik_controllers()[-1]
        fk_pv = limb.get_ik_snap()[0]
        ik_snap = limb.get_ik_snap()[-1]
    if sole_limb is not None:
        match_ik_to_fk_toe(sole_limb, is_mirror)
    snap_item(ik_pv, fk_pv)
    snap_item(ik_ctrl, ik_snap)


def switch_kinematics(switch_anim):
    # get switch attr
    switch_attr_val = pm.getAttr('{}.ik'.format(switch_anim))
    switch_attr = pm.Attribute('{}.ik'.format(switch_anim))
    LOGGER.info('switch_attr : {}'.format(switch_attr))

    limb = pm.listConnections('{}.{}'.format(
        switch_anim, AttributesEnum.PYMEL_LIMB_PLUG), d=False, s=True)[0]
    pymel_limb = PymelLimb(limb)

    is_mirror = False
    if switch_anim.startswith('r_'):
        is_mirror = True

    get_sole(pymel_limb)

    if switch_attr_val == 0:
        match_ik_to_fk(pymel_limb, is_mirror)
    else:
        match_fk_to_ik(pymel_limb, is_mirror)
    set_value(switch_attr)


def switch_kinematics_on_selected():
    """
    Switch Kinematics on selection
    """
    selection = pm.ls(sl=True)

    for item in selection:
        switch_anim = get_switch_anim(item)
        LOGGER.info('switch_anim : {}'.format(switch_anim))
        switch_kinematics(switch_anim)

