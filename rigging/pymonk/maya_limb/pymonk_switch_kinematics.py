import pymel.core as pm
from smks_core.logging import LOGGER
from smks_core.rigging.pymonk.maya_limb.pymel_limb_attributes \
    import AttributesEnum
from smks_core.rigging.pymonk.maya_limb.pymel_limb import PymelLimb
from smks_core.rigging.switch_kinematics import snap_item
from smks_core.rigging.switch_kinematics import set_value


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
        if not pm.getAttr('{}.{}'.format(limb, AttributesEnum.IK_FK)):
            raise NoSwitchError(
                'The selected item is not linked'
                ' to a limb with ik_fk attribute')
        switch_ctrl = pm.listConnections('{}.{}'.format(
            limb, attr))[0]
        return switch_ctrl


def match_fk_to_ik(limb, is_mirror=False):
    LOGGER.info('match_fk_to_ik')
    if is_mirror:
        ik_jnts = limb.get_ik_joints_mirror()
        fk_ctrls = limb.get_fk_controllers_mirror()
    else:
        ik_jnts = limb.get_ik_joints()
        fk_ctrls = limb.get_fk_controllers()
    for i in range(0, len(ik_jnts)):
        snap_item(fk_ctrls[i], ik_jnts[i])


def match_ik_to_fk(limb, is_mirror=False):
    LOGGER.info('match_ik_to_fk')
    if is_mirror:
        ik_pv = limb.get_ik_controllers_mirror()[0]
        ik_ctrl = limb.get_ik_controllers_mirror()[-1]
        fk_pv = limb.get_fk_pv_mirror()[0]
        fk_ctrl = limb.get_fk_controllers_mirror()[-1]
    else:
        ik_pv = limb.get_ik_controllers()[0]
        ik_ctrl = limb.get_ik_controllers()[-1]
        fk_pv = limb.get_fk_pv()[0]
        fk_ctrl = limb.get_fk_controllers()[-1]
    snap_item(ik_pv, fk_pv)
    snap_item(ik_ctrl, fk_ctrl)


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
