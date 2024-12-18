from smks_core.pymonk.maya.builders.enums import PartBuilder
from smks_core.pymonk.maya.limb_recursive_decorators import (
    from_parent_to_children)
from smks_core.pymonk.maya.maya_limbs.maya_limb import MayaLimb


def build_limb(limb: MayaLimb, part_builder: PartBuilder):
    builder_manager_type = part_builder.value
    builder_manager = builder_manager_type(limb)
    builder_manager.build()
    limb.progress.run_progress_handlers()


def unbuild_limb(limb: MayaLimb, part_builder: PartBuilder):
    builder_manager_type = part_builder.value
    builder_manager = builder_manager_type(limb)
    builder_manager.delete()
    limb.progress.run_progress_handlers()


@from_parent_to_children
def build_limb_recursively(limb: MayaLimb, part_builder: PartBuilder):
    build_limb(limb, part_builder)


@from_parent_to_children
def unbuild_limb_recursively(limb: MayaLimb, part_builder: PartBuilder):
    unbuild_limb(limb, part_builder)
