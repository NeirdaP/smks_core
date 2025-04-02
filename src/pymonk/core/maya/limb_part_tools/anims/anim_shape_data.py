from smks_core.src.maya.nodes.dag.shapes.nurbs import get_curve_scripts
from smks_core.src.pymonk.core.maya.limb_hierarchy_tools import (
    get_children_limbs)
from smks_core.src.pymonk.core.maya.maya_limbs.maya_limb import MayaLimb


def get_anims_shape_data(limb: MayaLimb, recursive: bool=None):
    if recursive is None:
        recursive = False

    shapes_dict = get_curve_scripts(limb.anims)
    if recursive:
        children = get_children_limbs(limb)
        for child in children:
            shapes_dict.update(get_anims_shape_data(child, recursive))

    return shapes_dict
