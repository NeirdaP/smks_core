from smks_core.maya.rigging.script_curve import get_curve_scripts
from smks_core.pymonk.maya.limb_hierarchy_tools import get_children_limbs
from smks_core.pymonk.maya.maya_limbs.maya_limb import MayaLimb


def get_guide_joints_shape_data(limb: MayaLimb, recursive: bool=None):
    if recursive is None:
        recursive = False
    shapes_dict = get_curve_scripts(limb.guide_joints)
    if recursive:
        children = get_children_limbs(limb)
        for child in children:
            shapes_dict.update(
                    get_guide_joints_shape_data(child, recursive))
    return shapes_dict
