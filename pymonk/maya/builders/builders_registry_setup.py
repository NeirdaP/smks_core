from typing import List, Type

from smks_core.pymonk.maya.builders.builders_registry import BuildersRegistry
from smks_core.pymonk.maya.builders.enums import Category
from smks_core.pymonk.maya.builders.eye.config import (EYE_SUB_BUILDERS as
                                                       _EYE_SUB_BUILDERS)
from smks_core.pymonk.maya.builders.guide_builders import (
    GUIDE_BUILDERS as _GUIDE_BUILDERS, GuideBuilder)
from smks_core.pymonk.maya.builders.mod_builders import (MOD_BUILDERS as
                                                         _MOD_BUILDERS)
from smks_core.pymonk.maya.builders.mod_builders.mod_builder import ModBuilder
from smks_core.pymonk.maya.builders.post_rig_builders import (
    POST_RIG_BUILDERS as _POST_RIG_BUILDERS)
from smks_core.pymonk.maya.builders.rig_builders import (RIG_BUILDERS as
                                                         _RIG_BUILDERS)
from smks_core.pymonk.maya.builders.rig_builders.rig_builder import RigBuilder

BUILDERS_REGISTRY = BuildersRegistry()
BUILDERS_REGISTRY.register_builders(Category.GUIDE, _GUIDE_BUILDERS)
BUILDERS_REGISTRY.register_builders(Category.MOD, _MOD_BUILDERS)
BUILDERS_REGISTRY.register_builders(Category.RIG, _RIG_BUILDERS)
BUILDERS_REGISTRY.register_builders(Category.RIG, _EYE_SUB_BUILDERS)
BUILDERS_REGISTRY.register_builders(Category.POST_RIG, _POST_RIG_BUILDERS)


def get_guide_builders(builder_names: List[str]) -> List[Type[GuideBuilder]]:
    return BUILDERS_REGISTRY.get_category_builders(Category.GUIDE,
                                                   builder_names)

def get_rig_builders(builder_names: List[str]) -> List[Type[RigBuilder]]:
    return BUILDERS_REGISTRY.get_category_builders(Category.RIG, builder_names)


def get_mod_builders(builder_names: List[str]) -> List[Type[ModBuilder]]:
    return BUILDERS_REGISTRY.get_category_builders(Category.MOD, builder_names)


def get_post_rig_builders(builder_names: List[str]) -> List[Type[RigBuilder]]:
    return BUILDERS_REGISTRY.get_category_builders(Category.POST_RIG,
                                                   builder_names)