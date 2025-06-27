"""
API used by AutoMonk MEL system to run python patches and tools
"""
import traceback
from smks_core.src.maya.rigging.automonk import rotate_orders_tools
from smks_core.src.maya.rigging.automonk import (patch, character_sets, tools,
                                                 pickers)
from smks_core.src.logging.singletons import LOGGER
from smks_core.src.maya.rigging.automonk.rotate_orders_tools import (
    set_automonk_rotate_orders)


def pass_exceptions(func):
    """Decorator that passes any exception to avoid code crash. Use with care"""

    def inner(*args, **kwargs):
        result = None
        try:
            result = func(*args, **kwargs)
        except Exception as e:
            traceback.print_exc()
            LOGGER.warning('function {}() failed and raised: {}'.format(
                func.__name__, str(e)))
            pass
        LOGGER.debug('result {}'.format(result))
        return result
    inner.__name__ = func.__name__
    inner.__doc__ = func.__doc__
    return inner


@pass_exceptions
def duplicate_template_joints(*args, **kwargs):
    return tools.duplicate_template_joints(*args, **kwargs)


@pass_exceptions
def set_rotate_orders():
    set_automonk_rotate_orders()


@pass_exceptions
def blend_rotate_orders():
    rotate_orders_tools.blend_rotate_orders()


@pass_exceptions
def create_character_sets(type_suffix):
    character_sets.create_character_sets(type_suffix)


@pass_exceptions
def import_body_picker():
    return pickers.import_body_picker()


@pass_exceptions
def import_facial_picker():
    return pickers.import_facial_picker()


# @pass_exceptions
def store_reset_attr():
    tools.store_items_reset_attr_data()


# @pass_exceptions
def set_snap_target(*args, **kwargs):
    """Set string attribute value to hold snap_target item name"""
    tools.set_snap_target(*args, **kwargs)


def create_prop_anim():
    tools.create_prop_anim()


def patch_prop_offset():
    patch.prop_offset()


def set_auto_color():
    tools.set_auto_color()


def patch_all_limits():
    patch.all_limits()


@pass_exceptions
def patch_hand():
    patch.hand()


@pass_exceptions
def shoulder_twist_patch():
    for side in 'lr':
        patch.shoulder(side)
