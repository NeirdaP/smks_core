from collections import OrderedDict

from pymel.core import PyNode
from pymel.core.nodetypes import Transform

from smks_core.maya.naming_conventions.constants import (
    DEFAULT_NAMING_CONVENTION)
from smks_core.maya.naming_conventions.enums import SupaSide
from smks_core.maya.naming_conventions.naming_convention import (
    NamingConvention)
from smks_core.maya.naming_conventions.tools import get_mirror_name
from smks_core.maya.nodes.xforms.joints.joints import get_joint_radius
from smks_core.maya.nodes.xforms.cmds import get_world_matrix

from smks_core.pymonk.exceptions.limbs.guides import NoGuidesError
from smks_core.pymonk.maya.guide_tools import (restore_guides_placement,
                                               restore_guide_joints_radius)

from smks_core.pymonk.maya.limb_hierarchy_tools import get_children_limbs

from smks_core.pymonk.maya.maya_limbs.maya_limb import MayaLimb

from smks_core.python.object_types import check_type


def get_guides_matrices(limb: MayaLimb, recursive: bool=None):
    """
    Retrieve a dictionary containing world matrices or joint radii for
    guides and guide joints.

    Args:
        limb:
        recursive: Set to True to get elements recursively. Default: None.

    Returns:
        OrderedDict: A dictionary where keys are guide or guide_joint names
                     , and values are corresponding world matrices or joint
                     radii.

    Example:
        The method can be called like this:
        result = instance_of_class.get_guides_matrix(recursive=True)
        print(result)
        {'guide1': matrix1, 'guide2': matrix2, 'joint1': radius1, 'joint2':
        radius2}
    """
    matrices_dict = OrderedDict()
    if limb.guides:
        for guide in limb.guide_names_for_placement:
            matrices_dict[guide] = get_world_matrix(guide)
        for guide_joint in limb.guide_joint_names:
            matrices_dict[guide_joint] = get_joint_radius(guide_joint)
        # TODO - Add followers connections ? (generally lost when
        #  rebuilding guides)

    if recursive:
        children = get_children_limbs(limb)
        for child in children:
            matrices_dict.update(get_guides_matrices(child, recursive))
    return matrices_dict


def get_mirror_guide(
        guide: Transform, from_side=SupaSide.LEFT,
        naming_convention: NamingConvention=DEFAULT_NAMING_CONVENTION) \
        -> PyNode:
    """
    For three sided limbs, allow to get the appropriate mirror guide.
    TODO - Change to avoid using a name based function.
    """
    mirror_name = get_mirror_name(f'{guide}', from_side=from_side,
                                  naming_convention=naming_convention)
    return PyNode(mirror_name)


def get_mirror_guide_joint(
        guide_joint, from_side=SupaSide.LEFT,
        naming_convention: NamingConvention=DEFAULT_NAMING_CONVENTION) \
        -> PyNode:
    """
    TODO - Change to avoid using a name based function.
    Args:
        guide_joint:
        from_side:
        naming_convention:

    Returns:

    """
    mirror_name = get_mirror_name(f'{guide_joint}', from_side=from_side,
                                  naming_convention=naming_convention)
    return PyNode(mirror_name)


def set_guides_matrices(limb: MayaLimb, matrix_dict: OrderedDict,
                        recursive: bool=None):
    """
    Set the placement matrices and joint radii for guides and guide joints
    based on the provided dictionary.

    Args:
        limb:
        matrix_dict (dict or OrderedDict): A dictionary where keys are
        guide or guide_joint names, and values are corresponding world matrices
        or joint radii.
        recursive (bool, optional): If True, apply matrices to child elements
        recursively. Defaults to False.

    Raises:
        TypeError: If matrix_dict is not a dictionary or an ordered
        dictionary.
        NoGuidesError:

    Example:
        The method can be called like this:
        matrix_data = {'guide1': matrix1, 'guide2': matrix2,
        'joint1': radius1, 'joint2': radius2}
        instance_of_class.set_guides_matrix(matrix_data, recursive=True)
    """
    check_type(matrix_dict, (dict, OrderedDict))
    if not limb.guides:
        raise NoGuidesError(f'{limb} has no guides.')
    restore_guides_placement(limb.guide_names_for_placement, matrix_dict)
    restore_guide_joints_radius(limb.guide_joint_names, matrix_dict)
    if recursive:
        children = get_children_limbs(limb)
        for child in children:
            set_guides_matrices(child, matrix_dict, recursive=recursive)
