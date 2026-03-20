from smks_core.src.maya.core.nodes.dg import MayaDgType
from smks_core.src.maya.naming_conventions import DEFAULT_NAMING_CONVENTION


ANIMATION_CONTROLLERS_SET = DEFAULT_NAMING_CONVENTION.compute_name(
        'all_anim', MayaDgType.OBJECT_SET)
ADDITIONAL_SET_NAME = DEFAULT_NAMING_CONVENTION.compute_name(
        'additional_anim', MayaDgType.OBJECT_SET)
