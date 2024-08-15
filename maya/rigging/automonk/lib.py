from smks_core.maya.naming_conventions.constants import DEFAULT_NAMING_CONVENTION

# Attributes
# String Attribute that hold snap target used during Switch Kinematics process
SNAP_TARGET_ATTR = 'snap_target'

# Controllers
# Props controllers used to attache the hand to a prop
PROP_CORE_NAME = 'prop'
PROP_OFFSET_CORE_NAME = '{}Offset'.format(PROP_CORE_NAME)

PROP_ANIM = DEFAULT_NAMING_CONVENTION.get_name(
    PROP_CORE_NAME, 'controller', side='center')
PROP_OFFSET_ANIM = DEFAULT_NAMING_CONVENTION.get_name(
    'propOffset', 'controller', side='center')

EXCEPTIONS = (
    'l_arm_3_fk_anim', 'r_arm_3_fk_anim', 'l_leg_3_fk_anim', 'r_leg_3_fk_anim')
ALL_ANIM_SET_NAME = DEFAULT_NAMING_CONVENTION.get_name(
    'all_anim', 'object_set')
ADDITIONNAL_SET_NAME = DEFAULT_NAMING_CONVENTION.get_name(
    'additionnal_anim', 'object_set')
