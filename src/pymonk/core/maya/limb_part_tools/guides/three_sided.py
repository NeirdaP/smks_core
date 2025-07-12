from typing import List

from pymel.core import PyNode
from pymel.core.nodetypes import Transform

from smks_core.src.maya.naming_conventions.maya_naming_convention import (
    MayaNamingConvention)
from smks_core.src.linguistics.naming_conventions.sides import SideName


def get_three_sided_limb_mirror_guide(
        guide: Transform, from_side: SideName,
        naming_convention: MayaNamingConvention) -> PyNode:
    """
    For three sided limbs, allow to get the appropriate mirror guide.
    TODO - Change to avoid using a name based function.
    """
    mirror_name = naming_convention.get_mirror_name(f'{guide}', from_side)
    return PyNode(mirror_name)


def get_three_sided_limb_mirror_guides(
        guides_to_mirror: List[Transform], from_side: SideName,
        naming_convention: MayaNamingConvention) -> List[PyNode]:
    mirror_guides = []
    for _ in guides_to_mirror:
        mirror_guide = get_three_sided_limb_mirror_guide(_, from_side,
                                                         naming_convention)
        mirror_guides.append(mirror_guide)
    return mirror_guides


def get_three_sided_limb_mirror_guide_joint(
        guide_joint, from_side: SideName,
        naming_convention: MayaNamingConvention) -> PyNode:
    """
    TODO - Change to avoid using a name based function.
    Args:
        guide_joint:
        from_side:
        naming_convention:

    Returns:

    """
    mirror_name = naming_convention.get_mirror_name(f'{guide_joint}',
                                                    from_side)
    return PyNode(mirror_name)


def get_three_sided_limb_mirror_guide_joints(
        guide_joints_to_mirror: List[Transform], from_side: SideName,
        naming_convention: MayaNamingConvention) -> List[PyNode]:
    _mirror_guide_joints = []
    for _ in guide_joints_to_mirror:
        mirror_guide = get_three_sided_limb_mirror_guide_joint(
                _, from_side, naming_convention)
        _mirror_guide_joints.append(mirror_guide)
    return _mirror_guide_joints
