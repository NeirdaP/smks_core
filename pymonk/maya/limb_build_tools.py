from typing import Tuple

from smks_core.maya.nodes.xforms.change_shape import set_items_shape_data
from smks_core.pymonk.enums.pymonk_enum import PymonkEnum
from smks_core.pymonk.exceptions.limb_models import (
    MissingLimbModelAttributeError)
from smks_core.pymonk.limbs.limb_builder_manager import LimbBuilderManager
from smks_core.pymonk.maya.builders.builder_managers.tools import (
    get_builder_manager)
from smks_core.pymonk.maya.builders.enums import Category
from smks_core.pymonk.maya.constants import MIRROR_VECTOR
from smks_core.pymonk.maya.limb_attributes import LimbAttribute
from smks_core.pymonk.maya.limb_recursive_decorators import (
    from_parent_to_children)
from smks_core.pymonk.maya.limb_tools import delete_limb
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


def mirror_limb(limb: MayaLimb, category: Category,
                from_side: PymonkEnum.LEFT,
                mirror_vector: Tuple[int, int, int] = MIRROR_VECTOR,
                custom_shapes: bool = False):
    builder_manager_type = get_builder_manager(category)
    builder_manager = builder_manager_type()
    builder_manager.mirror(limb, from_side=from_side,
                           mirror_vector=mirror_vector,
                           custom_shapes=custom_shapes)


def set_level_of_detail(limb: MayaLimb, level):
    """
    Set the level of detail for the display attributes of the current limb.

    Args:
        limb:
        level: The level of detail.

    Returns:
        None.

    Raises:
        ValueError: If the level is not between 1 and 3.
    """
    assert -1 < level < 3, f'Expected a level of 0, 1 or 2, got: {level}.'
    level_0_attributes = (None,)
    level_1_attributes = (LimbAttribute.BEND_ANIMS_DISPLAY,)
    level_2_attributes = (LimbAttribute.BEND_ANIMS_DISPLAY,
                          LimbAttribute.MICRO_ANIMS_DISPLAY)
    visible_attributes = (level_0_attributes, level_1_attributes,
                          level_2_attributes)[level]
    for attribute_name in level_2_attributes:
        try:
            attribute = limb.attribute.get(attribute_name)
            state = attribute_name in visible_attributes
            attribute.set(state)
        except MissingLimbModelAttributeError as e:
            pass


@from_parent_to_children
def set_guide_joints_shape_data_recursively(limb, shape_data_dict):
    set_items_shape_data(limb.guide_joints, shape_data_dict)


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
        limb: MayaLimb, category: Category, from_side=PymonkEnum.LEFT,
        mirror_vector: Tuple[int, int, int] = MIRROR_VECTOR,
        custom_shapes: bool = False):
    mirror_limb(limb, category,
                from_side=from_side,
                mirror_vector=mirror_vector,
                custom_shapes=custom_shapes)


@from_parent_to_children
def set_level_of_detail_recursively(limb: MayaLimb, level):
    set_level_of_detail(limb, level)
