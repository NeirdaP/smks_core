# Picker Functions
from maya import cmds
from smks_core.rigging import switch_kinematics as sk
from smks_core.rigging import reset_attributes


def display_selection():
    cmds.headsUpMessage(
        'Selected {} controllers'.format(len(cmds.ls(sl=True))), time=2)


def display_selection_afterwards(func):
    """Decorator that allows undoing any given function in a single undo."""
    def inner(*args, **kwargs):
        result = None
        try:
            result = func(*args, **kwargs)
        except Exception as e:
            import traceback
            # LOGGER.warning(str(e))
            traceback.print_exc()
            raise e
        finally:
            display_selection()
        # LOGGER.debug('result {}'.format(result))
        return result
    inner.__name__ = func.__name__
    inner.__doc__ = func.__doc__
    return inner



@display_selection_afterwards
def select_all(picker_prefix):
    """Select Body and Facial"""
    cmds.select(
        '{}*_anim'.format(picker_prefix),
        '{}facial:*_anim'.format(picker_prefix),
        r=True)

@display_selection_afterwards
def select_body(picker_prefix):
    cmds.select('{}*_anim'.format(picker_prefix), r=True)

@display_selection_afterwards
def select_facial(picker_prefix):
    cmds.select('{}facial:*_anim'.format(picker_prefix), r=True)

def switch_l_arm_kinematics(picker_prefix, switch_anim='l_arm_switch_anim'):
    sk.switch_kinematics('{}{}'.format(picker_prefix, switch_anim))

def switch_r_arm_kinematics(picker_prefix, switch_anim='r_arm_switch_anim'):
    sk.switch_kinematics('{}{}'.format(picker_prefix, switch_anim))

def switch_l_leg_kinematics(picker_prefix, switch_anim='l_leg_switch_anim'):
    sk.switch_kinematics('{}{}'.format(picker_prefix, switch_anim))

def switch_r_leg_kinematics(picker_prefix, switch_anim='r_leg_switch_anim'):
    sk.switch_kinematics('{}{}'.format(picker_prefix, switch_anim))

def switch_kinematics_on_selected():
    sk.switch_kinematics_on_selected()

def reset_selected():
    reset_attributes.reset_items_attrs(cmds.ls(sl=True, type='transform'))
