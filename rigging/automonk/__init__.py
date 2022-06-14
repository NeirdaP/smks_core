"""
API used by AutoMonk MEL system to run python patches and tools
"""
from smks_core.rigging.automonk import rotate_orders_tools
from smks_core.rigging.automonk import character_sets
from smks_core.rigging.automonk import pickers
from smks_core.rigging.automonk import patch
from smks_core.rigging.automonk import tools


def duplicate_template_joints(*args, **kwargs):
    return tools.duplicate_template_joints(*args, **kwargs)


def set_rotate_orders():
    rotate_orders_tools.set_rotate_orders()


def blend_rotate_orders():
    # rotate_orders_tools.blend_rotate_orders()
    rotate_orders_tools.blend_rotate_orders_safe()


def create_character_sets(type_suffix):
    character_sets.create_character_sets(type_suffix)


def import_body_picker():
    return pickers.import_body_picker()


def import_facial_picker():
    return pickers.import_facial_picker()


def store_reset_attr():
    tools.store_items_reset_attr_data()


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


def patch_hand():
    # patch.hand()
    patch.hand_safe()


def shoulder_twist_patch():
    for side in ('lr'):
        patch.shoulder(side)
