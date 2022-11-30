import pymel.core as pm
from smks_core.logging import LOGGER
from smks_core.rigging.pymonk.maya_limb.pymel_limb_attributes \
    import AttributesEnum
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


def switch_kinematics(switch_anim):
    # get switch attr
    switch_attr_val = pm.getAttr('{}.ik'.format(switch_anim))
    switch_attr = pm.Attribute('{}.ik'.format(switch_anim))
    LOGGER.info('switch_attr : {}'.format(switch_attr))

    # defined mode (IK -> FK, FK -> IK)
    mode = 'test'

    # identify source/target couple (through custom attribute connexion?)
    source = 'test'
    target = 'test'

    # get worldspace matrix from source
    source_ws_matrix = 'test'

    # apply world space matrix to target
    # pm.xform(target, ws=True, matrix=source_ws_matrix)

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
