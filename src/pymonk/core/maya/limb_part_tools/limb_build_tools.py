from smks_core.src.maya.naming_conventions.sides import SideName
from smks_core.src.pymonk.core.limbs.limb_builder_manager import LimbBuilderManager
from smks_core.src.pymonk.core.maya.builders.builder_managers.tools import (
    get_builder_manager)
from smks_core.src.pymonk.core.maya.builders.enums import Category
from smks_core.src.maya.maths.constants import MIRROR_VECTOR
from smks_core.src.pymonk.core.maya.limb_part_tools.limb_recursive_decorators import (
    from_parent_to_children)
from smks_core.src.pymonk.core.maya.limb_tools import delete_limb
from smks_core.src.pymonk.core.maya.maya_limbs.maya_limb import MayaLimb
from smks_core.src.python.maths.vectors.data_formats import Vector3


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


def mirror_limb(limb: MayaLimb, category: Category,
                from_side: SideName.LEFT,
                mirror_vector: Vector3 = MIRROR_VECTOR,
                custom_shapes: bool = False):
    builder_manager_type = get_builder_manager(category)
    builder_manager = builder_manager_type()
    builder_manager.mirror(limb, from_side=from_side,
                           mirror_vector=mirror_vector,
                           custom_shapes=custom_shapes)


@from_parent_to_children
def build_limb_recursively(limb: MayaLimb, category: Category):
    build_limb(limb, category)


@from_parent_to_children
def unbuild_limb_recursively(limb: MayaLimb, category: Category):
    unbuild_limb(limb, category)


def delete_limb_and_children(limb: MayaLimb):
    limb.progress.add_handlers(limb.progress.handlers)
    unbuild_limb_recursively(limb, Category.RIG)
    unbuild_limb_recursively(limb, Category.MOD)
    unbuild_limb_recursively(limb, Category.GUIDE)
    delete_limb(limb, recursive=True)


@from_parent_to_children
def mirror_limb_recursively(
        limb: MayaLimb, category: Category, from_side=SideName.LEFT,
        mirror_vector: Vector3 = MIRROR_VECTOR,
        custom_shapes: bool = False):
    mirror_limb(limb, category,
                from_side=from_side,
                mirror_vector=mirror_vector,
                custom_shapes=custom_shapes)
