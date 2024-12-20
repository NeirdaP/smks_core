from smks_core.maya.nodes.attributes.attribute_types import DoubleAttr
from smks_core.maya.nodes.tools import add_model_attribute

from smks_core.pymonk.enums.pymonk_enum import PymonkEnum
from smks_core.pymonk.maya.builders.builder_managers.tools import (
    get_builder_manager)
from smks_core.pymonk.maya.builders.enums import Category
from smks_core.pymonk.maya.maya_limbs.maya_limb import MayaLimb
from smks_core.pymonk.maya.limb_hierarchy_tools import get_children_limbs


def get_auto_orient_weight_attr(attr_holder, ln, dv=0.3):
    attr_model = DoubleAttr(f'{ln}_auto_orient', min_value=0, max_value=1,
                            dv=dv, keyable=True)
    blend_attr = add_model_attribute(f'{attr_holder}', attr_model)
    return blend_attr


def mirror_limb_part(limb: MayaLimb, category: Category,
                     from_side=None, mirror_vector=None,
                     custom_shapes=None, recursive: bool=None):
    if from_side is None:
        from_side = PymonkEnum.LEFT

    if mirror_vector is None:
        mirror_vector = -1, 1, 1

    if custom_shapes is None:
        custom_shapes = False

    builder_manager_type = get_builder_manager(category)
    builder_manager = builder_manager_type()
    builder_manager.mirror(limb, from_side, mirror_vector, custom_shapes)

    limb.progress.run_progress_handlers()

    if recursive:
        children = get_children_limbs(limb)
        for child in children:
            mirror_limb_part(child, from_side, mirror_vector, custom_shapes)
