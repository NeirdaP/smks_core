from enum import Enum
from typing import Type

from smks_core.pymonk.limbs.limb_builder_manager import LimbBuilderManager
from smks_core.pymonk.maya.builders.builder_managers.\
    maya_limb_guide_builder_manager import MayaLimbGuideBuilderManager
from smks_core.pymonk.maya.builders.builder_managers.\
    maya_limb_mod_builder_manager import MayaLimbModBuilderManager
from smks_core.pymonk.maya.builders.builder_managers.\
    maya_limb_post_rig_builder_manager import MayaLimbPostRigBuilderManager
from smks_core.pymonk.maya.builders.builder_managers.\
    maya_limb_rig_builder_manager import MayaLimbRigBuilderManager
from smks_core.pymonk.maya.builders.enums import Category


def get_builder_manager(category: Category) -> Type[LimbBuilderManager]:
    if category is Category.GUIDE:
        return MayaLimbGuideBuilderManager
    elif category is Category.MOD:
        return MayaLimbModBuilderManager
    elif category is Category.RIG:
        return MayaLimbRigBuilderManager
    elif category is Category.POST_RIG:
        return MayaLimbPostRigBuilderManager


def get_rig_builder_manager() -> Type[MayaLimbRigBuilderManager]:
    return MayaLimbRigBuilderManager


class PartBuilder(Enum):
    GUIDE = get_builder_manager(Category.GUIDE)
    MOD = get_builder_manager(Category.MOD)
    RIG = get_builder_manager(Category.RIG)
    POST_RIG = get_builder_manager(Category.POST_RIG)
