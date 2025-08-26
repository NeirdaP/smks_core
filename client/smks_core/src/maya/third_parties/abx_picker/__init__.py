# Picker Functions
from maya import cmds
from smks_core.src.logging.singletons import LOGGER
from smks_core.src.maya.animation.pymel import reset_items_attrs
from smks_core.src.maya.rigging.switch_kinematics import switch_kinematics
from smks_core.src.pipe.constants import FACIAL_NS


ABX_SUFFIX = '_PIKR'
ABX_NODE_TYPE = 'geometryVarGroup'


def display_selection():
    cmds.headsUpMessage(
        'Selected {} controllers'.format(len(cmds.ls(sl=True))), time=2)


def get_scene_pickers():
    """
    :return: list of abx_picker nodes in the scene.
    :rtype: list
    """
    return [node for node in cmds.ls(type=ABX_NODE_TYPE)
            if node.endswith(ABX_SUFFIX)]


#  ____                           _
# |  _ \  ___  ___ ___  _ __ __ _| |_ ___  _ __
# | | | |/ _ \/ __/ _ \| '__/ _` | __/ _ \| '__|
# | |_| |  __/ (_| (_) | | | (_| | || (_) | |
# |____/ \___|\___\___/|_|  \__,_|\__\___/|_|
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


#     _    _         _                  _
#    / \  | |__  ___| |_ _ __ __ _  ___| |_
#   / _ \ | '_ \/ __| __| '__/ _` |/ __| __|
#  / ___ \| |_) \__ \ |_| | | (_| | (__| |_
# /_/   \_\_.__/|___/\__|_|  \__,_|\___|\__|
@display_selection_afterwards
def select_patterns(
        picker_prefix, patterns, side='*', suffix='anim', extra_prefix=None,
        *args, **kwargs):

    LOGGER.info('patterns: {}'.format(patterns))
    if side != '*':
        side = '{}_'.format(side)
    if suffix:
        suffix = '_{}'.format(suffix)
    namespace = ''.join([_f for _f in [picker_prefix, extra_prefix] if _f])
    name_patterns = [
        '{}{}{}*{}'.format(namespace, side, _, suffix) for _ in patterns]
    LOGGER.info('name_patterns: {}'.format(name_patterns))
    controllers = cmds.ls(name_patterns, r=True, type='transform')
    LOGGER.info('controllers: {}'.format(controllers))
    cmds.select(controllers, *args, **kwargs)


# -----------------------------------------------------------------------------
#   ____      _ _ _                _
#  / ___|__ _| | | |__   __ _  ___| | _____
# | |   / _` | | | '_ \ / _` |/ __| |/ / __|
# | |__| (_| | | | |_) | (_| | (__|   <\__ \
#  \____\__,_|_|_|_.__/ \__,_|\___|_|\_\___/
# ------------------------------------------------------------------------------

#  _  ___                            _   _
# | |/ (_)_ __   ___ _ __ ___   __ _| |_(_) ___ ___
# | ' /| | '_ \ / _ \ '_ ` _ \ / _` | __| |/ __/ __|
# | . \| | | | |  __/ | | | | | (_| | |_| | (__\__ \
# |_|\_\_|_| |_|\___|_| |_| |_|\__,_|\__|_|\___|___/
def switch_l_arm_kinematics(picker_prefix, switch_anim='l_arm_switch_anim'):
    switch_kinematics('{}{}'.format(picker_prefix, switch_anim))


def switch_r_arm_kinematics(picker_prefix, switch_anim='r_arm_switch_anim'):
    switch_kinematics('{}{}'.format(picker_prefix, switch_anim))


def switch_l_leg_kinematics(picker_prefix, switch_anim='l_leg_switch_anim'):
    switch_kinematics('{}{}'.format(picker_prefix, switch_anim))


def switch_r_leg_kinematics(picker_prefix, switch_anim='r_leg_switch_anim'):
    switch_kinematics('{}{}'.format(picker_prefix, switch_anim))


def switch_kinematics_on_selected():
    switch_kinematics_on_selected()


#  ____                _        _   _   _
# |  _ \ ___  ___  ___| |_     / \ | |_| |_ _ __
# | |_) / _ \/ __|/ _ \ __|   / _ \| __| __| '__|
# |  _ <  __/\__ \  __/ |_   / ___ \ |_| |_| |
# |_| \_\___||___/\___|\__| /_/   \_\__|\__|_|
def reset_selected():
    reset_items_attrs(cmds.ls(sl=True, type='transform'))


#  ____       _           _   _
# / ___|  ___| | ___  ___| |_(_) ___  _ __
# \___ \ / _ \ |/ _ \/ __| __| |/ _ \| '_ \
#  ___) |  __/ |  __/ (__| |_| | (_) | | | |
# |____/ \___|_|\___|\___|\__|_|\___/|_| |_|
def select_brow(picker_prefix, side, *args, **kwargs):
    select_patterns(
        picker_prefix=picker_prefix,
        side=side,
        patterns=('brow', ),
        extra_prefix=FACIAL_NS,
        *args, **kwargs)


def select_eye(picker_prefix, side, *args, **kwargs):
    select_patterns(
        picker_prefix=picker_prefix,
        side=side,
        patterns=('eye', 'lid'),
        extra_prefix=FACIAL_NS,
        *args, **kwargs)


def select_l_brow(picker_prefix, side='l', *args, **kwargs):
    select_brow(
        picker_prefix,
        side=side,
        *args, **kwargs)


def select_r_brow(picker_prefix, side='r', *args, **kwargs):
    select_brow(
        picker_prefix,
        side=side,
        *args, **kwargs)


def select_l_eye(picker_prefix, side='l', *args, **kwargs):
    select_eye(
        picker_prefix,
        side=side,
        *args, **kwargs)


def select_r_eye(picker_prefix, side='r', *args, **kwargs):
    select_eye(
        picker_prefix,
        side=side,
        *args, **kwargs)


#  ____       _           _        _    _ _
# / ___|  ___| | ___  ___| |_     / \  | | |
# \___ \ / _ \ |/ _ \/ __| __|   / _ \ | | |
#  ___) |  __/ |  __/ (__| |_   / ___ \| | |
# |____/ \___|_|\___|\___|\__| /_/   \_\_|_|
def select_brows_all(picker_prefix, side='*', *args, **kwargs):
    select_brow(
        picker_prefix,
        side=side,
        *args, **kwargs)


def select_eyes_all(picker_prefix, side='*', *args, **kwargs):
    select_eye(
        picker_prefix,
        side=side,
        *args, **kwargs)


def select_nose_all(picker_prefix, side='*', *args, **kwargs):
    select_patterns(
        picker_prefix=picker_prefix,
        side=side,
        patterns=('nose', 'nostril'),
        extra_prefix=FACIAL_NS,
        *args, **kwargs)


def select_mouth_all(picker_prefix, side='*', *args, **kwargs):
    select_patterns(
        picker_prefix=picker_prefix,
        side=side,
        patterns=('mouth', 'lip', 'teeth', 'tongue', 'corner', 'jaw'),
        extra_prefix=FACIAL_NS,
        *args, **kwargs)
    # Add teeth which is outside of facial namespace
    kwargs['add'] = True
    select_patterns(
        picker_prefix=picker_prefix,
        side=side,
        patterns=('teeth', ),
        extra_prefix=None,
        *args, **kwargs)


def select_body(picker_prefix, side='*', *args, **kwargs):
    """Select Body"""
    select_patterns(
        picker_prefix=picker_prefix,
        side=side,
        patterns=('*', ),
        extra_prefix=None,
        *args, **kwargs)
    kwargs['deselect'] = True
    select_facial(picker_prefix, side=side, *args, **kwargs)


def select_facial(picker_prefix, side='*', *args, **kwargs):
    """Select Facial"""
    select_patterns(
        picker_prefix=picker_prefix,
        side=side,
        patterns=('*', ),
        extra_prefix=FACIAL_NS,
        *args, **kwargs)
    kwargs['add'] = True
    select_brows_all(picker_prefix, *args, **kwargs)
    select_eyes_all(picker_prefix, *args, **kwargs)
    select_nose_all(picker_prefix, *args, **kwargs)
    select_mouth_all(picker_prefix, *args, **kwargs)


def select_all(picker_prefix, side='*', *args, **kwargs):
    """Select Body and Facial"""
    select_body(picker_prefix, side=side, *args, **kwargs)
    kwargs['add'] = True
    select_facial(picker_prefix, side=side, *args, **kwargs)


@display_selection_afterwards
def select_remains(picker_prefix, side='*', *args, **kwargs):
    """Select Body and Facial"""
    select_all(picker_prefix, side=side, *args, **kwargs)
    cmds.select('all_anim_set', d=True)


@display_selection_afterwards
def select_additionnal(
        picker_prefix,
        additionnal_set='additionnal_anim_set', *args, **kwargs):
    cmds.select('{}{}'.format(picker_prefix, additionnal_set), *args, **kwargs)
