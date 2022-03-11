"""
API used by AutoMonk MEL system to run python patches and tools
"""
from . import rotate_orders
from . import character_sets
from . import pickers
from . import patch
from . import reset_attribute_values
from . import automonk_tools


def set_rotate_orders():
    rotate_orders.set_rotate_orders()


def blend_rotate_orders():
    rotate_orders.blend_rotate_orders()


def create_character_sets(type_suffix):
    character_sets.create_character_sets(type_suffix)


def import_body_picker():
    return pickers.import_body_picker()


def import_facial_picker():
    return pickers.import_facial_picker()


def shoulder_twist_patch():
    for side in ('lr'):
        patch.shoulder(side)


def patch_all_limits():
    patch.patch_all_limits()


def store_reset_attr():
    reset_attribute_values.store_items_reset_attr_data()


def set_snap_target(*args, **kwargs):
    """Set string attribute value to hold snap_target item name"""
    automonk_tools.set_snap_target(*args, **kwargs)


def create_prop_anim():
    automonk_tools.create_prop_anim()


def patch_prop_offset():
    automonk_tools.patch_prop_offset()


def set_auto_color():
    automonk_tools.set_auto_color()


def patch_limb_3_fk():
    automonk_tools.patch_limb_3_fk()


def duplicate_template_joints(*args, **kwargs):
    return automonk_tools.duplicate_template_joints(*args, **kwargs)
