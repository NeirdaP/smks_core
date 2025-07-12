from enum import Enum
from typing import Type

from smks_core.src.logging.singletons import LOGGER
from smks_core.src.linguistics.naming_conventions.sides import SideName
from smks_core.src.pymonk.core.limbs.limb_builder_manager import (
    LimbBuilderManager)
from smks_core.src.pymonk.core.maya.builders.builder_managers.\
    maya_limb_guide_builder_manager import MayaLimbGuideBuilderManager
from smks_core.src.pymonk.core.maya.builders.builder_managers.\
    maya_limb_mod_builder_manager import MayaLimbModBuilderManager
from smks_core.src.pymonk.core.maya.builders.builder_managers.\
    maya_limb_post_guide_builder_manager import MayaLimbPostGuideBuilderManager
from smks_core.src.pymonk.core.maya.builders.builder_managers.\
    maya_limb_post_rig_builder_manager import MayaLimbPostRigBuilderManager
from smks_core.src.pymonk.core.maya.builders.builder_managers.\
    maya_limb_rig_builder_manager import MayaLimbRigBuilderManager
from smks_core.src.pymonk.core.maya.builders.enums import Category
from smks_core.src.maya.maths.constants import MIRROR_VECTOR
from smks_core.src.pymonk.core.maya.limb_hierarchy_tools import (
    get_children_limbs)
from smks_core.src.pymonk.core.maya.maya_limbs.maya_limb import MayaLimb


def get_builder_manager(category: Category) -> Type[LimbBuilderManager]:
    if category is Category.GUIDE:
        return MayaLimbGuideBuilderManager
    if category is Category.POST_GUIDE:
        return MayaLimbPostGuideBuilderManager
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


def mirror_limb_part(limb: MayaLimb, category: Category,
                     from_side=SideName.LEFT,
                     mirror_vector=MIRROR_VECTOR, custom_shapes=False,
                     recursive: bool=None):

    builder_manager_type = get_builder_manager(category)
    LOGGER.info(f'builder_manager_type: {builder_manager_type}')
    builder_manager = builder_manager_type()
    builder_manager.mirror(limb, from_side, mirror_vector, custom_shapes)

    limb.progress.run_progress_handlers()

    if recursive:
        children = get_children_limbs(limb)
        for child in children:
            mirror_limb_part(child, from_side, mirror_vector, custom_shapes)
