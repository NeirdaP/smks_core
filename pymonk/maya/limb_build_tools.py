from smks_core.pymonk.limbs.limb_builder_manager import LimbBuilderManager
from smks_core.pymonk.maya.builders.builder_managers.tools import (
    get_builder_manager)
from smks_core.pymonk.maya.builders.enums import Category
from smks_core.pymonk.maya.limb_recursive_decorators import (
    from_parent_to_children)
from smks_core.pymonk.maya.maya_limbs.maya_limb import MayaLimb


def build_limb(limb: MayaLimb, category: Category):
    builder_manager_type = get_builder_manager(category)
    builder_manager = builder_manager_type()
    builder_manager.build(limb)
    limb.progress.run_progress_handlers()


def unbuild_limb(limb: MayaLimb, category: Category):
    builder_manager_type = get_builder_manager(category)
    builder_manager = builder_manager_type()
    assert isinstance(builder_manager, LimbBuilderManager)
    builder_manager.delete(limb)
    limb.progress.run_progress_handlers()


@from_parent_to_children
def build_limb_recursively(limb: MayaLimb, category: Category):
    build_limb(limb, category)


@from_parent_to_children
def unbuild_limb_recursively(limb: MayaLimb, category: Category):
    unbuild_limb(limb, category)
