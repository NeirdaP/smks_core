from smks_core.src.smks_utils.linguistics.naming_conventions import SideName
from smks_core.src.maya.naming_conventions.constants import (
    DEFAULT_NAMING_CONVENTION)
from smks_core.src.maya.nodes.dg.enums import MayaDgType
from smks_core.src.maya.nodes.rigging.enums import RigDagType

# Attributes
# String Attribute that hold snap target used during Switch Kinematics process
SNAP_TARGET_ATTR = 'snap_target'

# Controllers
# Props controllers used to attach the hand to a prop
PROP_CORE_NAME = 'prop'
PROP_OFFSET_CORE_NAME = f'{PROP_CORE_NAME}Offset'

PROP_ANIM = DEFAULT_NAMING_CONVENTION.get_name(PROP_CORE_NAME,
                                               RigDagType.CONTROLLER,
                                               side=SideName.CENTER)
PROP_OFFSET_ANIM = DEFAULT_NAMING_CONVENTION.get_name('propOffset',
                                                      RigDagType.CONTROLLER,
                                                      side=SideName.CENTER)

EXCEPTIONS = ('l_arm_3_fk_anim', 'r_arm_3_fk_anim',
              'l_leg_3_fk_anim', 'r_leg_3_fk_anim')
ALL_ANIM_SET_NAME = DEFAULT_NAMING_CONVENTION.get_name('all_anim',
                                                       MayaDgType.OBJECT_SET)
ADDITIONNAL_SET_NAME = DEFAULT_NAMING_CONVENTION.get_name('additional_anim',
                                                          MayaDgType.OBJECT_SET)
