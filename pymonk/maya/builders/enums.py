from enum import Enum

from smks_core.pymonk.maya.builders.builder_managers.\
    maya_limb_guide_builder_manager import MayaLimbGuideBuilderManager
from smks_core.pymonk.maya.builders.builder_managers.\
    maya_limb_mod_builder_manager import MayaLimbModBuilderManager
from smks_core.pymonk.maya.builders.builder_managers.\
    maya_limb_post_rig_builder_manager import MayaLimbPostRigBuilderManager
from smks_core.pymonk.maya.builders.builder_managers.\
    maya_limb_rig_builder_manager import MayaLimbRigBuilderManager


class Category(Enum):
    GUIDE = 'guide'
    MOD = 'mod'
    RIG = 'rig'


class PartBuilder(Enum):
    GUIDE = MayaLimbGuideBuilderManager
    MOD = MayaLimbModBuilderManager
    RIG = MayaLimbRigBuilderManager
    POST_RIG = MayaLimbPostRigBuilderManager
