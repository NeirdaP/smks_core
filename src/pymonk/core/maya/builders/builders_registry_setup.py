import pkgutil
import importlib
from typing import List, Type

from smks_core.src.pymonk.core.maya.builders import (guide_builders,
                                                     post_guide_builders,
                                                     mod_builders,
                                                     rig_builders,
                                                     post_rig_builders)
from smks_core.src.pymonk.core.maya.builders.builders_registry import (
    BuildersRegistry)
from smks_core.src.pymonk.core.maya.builders.enums import Category
from smks_core.src.pymonk.core.maya.builders.guide_builders.guide_builder\
    import GuideBuilder
from smks_core.src.pymonk.core.maya.builders.mod_builders.mod_builder import (
    ModMayaBuilder)
from smks_core.src.pymonk.core.maya.builders.post_guide_builders.\
    post_guide_builder import PostGuideBuilder
from smks_core.src.pymonk.core.maya.builders.rig_builders.rig_builder import (
    RigBuilder)


def get_builders(imported_package: object, suffix: str) -> set:
    """

    Args:
        imported_package:
        suffix:

    Returns:

    """
    builders = set()

    # Dynamically discover and load all mod builder classes
    for _, module_name, is_pkg in pkgutil.iter_modules(
            imported_package.__path__, imported_package.__name__ + "."):
        if not is_pkg:  # Skip sub-packages if any
            # Dynamically import the module
            module = importlib.import_module(module_name)

            # Look for builder classes in the module
            for attr_name in dir(module):
                attr = getattr(module, attr_name)
                if isinstance(attr, type): # is a class
                    if hasattr(attr, '__module__'):  # has __module__ attr
                        if attr.__module__ == module.__name__:  # is local
                            # TODO - Filter Private Classes and non matching
                            #  suffix.
                            builders.add(attr)

    return builders


setup = {Category.GUIDE: guide_builders,
         Category.POST_GUIDE: post_guide_builders,
         Category.MOD: mod_builders,
         Category.RIG: rig_builders,
         Category.POST_RIG: post_rig_builders}

BUILDERS_REGISTRY = BuildersRegistry()
for _, _pkg in setup.items():
    BUILDERS_REGISTRY.register_builders(_, get_builders(_pkg, _.value))


def get_guide_builders(builder_names: List[str]) -> List[Type[GuideBuilder]]:
    return BUILDERS_REGISTRY.get_category_builders(Category.GUIDE,
                                                   builder_names)

def get_post_guide_builders(
        builder_names: List[str]) -> List[Type[PostGuideBuilder]]:
    return BUILDERS_REGISTRY.get_category_builders(Category.POST_GUIDE,
                                                   builder_names)

def get_rig_builders(builder_names: List[str]) -> List[Type[RigBuilder]]:
    return BUILDERS_REGISTRY.get_category_builders(Category.RIG, builder_names)


def get_mod_builders(builder_names: List[str]) -> List[Type[ModMayaBuilder]]:
    return BUILDERS_REGISTRY.get_category_builders(Category.MOD, builder_names)


def get_post_rig_builders(builder_names: List[str]) -> List[Type[RigBuilder]]:
    return BUILDERS_REGISTRY.get_category_builders(Category.POST_RIG,
                                                   builder_names)
