from collections import OrderedDict
from typing import List, OrderedDict, Tuple, cast

from pymel import core as pm
from pymel.core.nodetypes import Transform

from smks_core.logging import LOGGER
from smks_core.maya.maths.constants import MIRROR_VECTOR

from smks_core.maya.nodes.xforms.cmds import get_world_matrix, set_world_matrix
from smks_core.maya.nodes.xforms.joints.joints import get_joint_radius
from smks_core.pymonk.exceptions.limbs.guides import NoGuidesError
from smks_core.pymonk.maya.limb_hierarchy_tools import get_children_limbs
from smks_core.pymonk.maya.limb_part_tools.guide_joints.guide_joint_attributes import \
    restore_guide_joints_radius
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


def restore_guides_placement(guide_names: List[str], matrix_dict: OrderedDict):
    for guide_name in guide_names:
        matrix = matrix_dict.get(guide_name)
        if matrix:
            set_world_matrix(guide_name, matrix)


def mirror_guide_xforms(guide: Transform, mirror_guide: Transform,
                        mirror_vector: Tuple[int, int , int]=MIRROR_VECTOR):
    LOGGER.debug(f'Mirroring guide: {guide} -> mirror_guide: {mirror_guide}')

    source_position = pm.xform(guide, q=True, ws=True, t=True)
    pm.xform(mirror_guide, ws=True,
             t=[a * b for a, b in zip(source_position, mirror_vector)])
    mirror_guide.radius.set(guide.radius.get())


def get_mirror_guides_xforms(guides: List[Transform], mirror_guides: List[Transform],
                             mirror_vector: Tuple[int, int, int]=MIRROR_VECTOR):
    LOGGER.info(f'guides: {guides}')
    LOGGER.info(f'mirror_guides: {mirror_guides}')
    LOGGER.info(f'mirror_vector: {mirror_vector}')
    for guide, mirror_guide in zip(guides, mirror_guides):
        mirror_guide_xforms(guide, mirror_guide, mirror_vector=mirror_vector)


def get_default_split_position(base_position: Tuple[float, float, float],
                               length: float,
                               direction: Tuple[float, float, float],
                               up_direction: Tuple[float, float, float],
                               i: int,
                               splits: int) -> Tuple[float,float, float]:
    """
    Calculate split position base on guide index, splits amount on the
    limbs, limbs direction, limbs up direction and base limbs position.
    Args:
        base_position:
        length:
        direction:
        up_direction:
        i:
        splits:

    Returns:
        split 3d position
    """
    split_position = [
        (d * length * (i + 1) / splits) + b + (u * .02 * length)
        for d, u, b in zip(direction, up_direction, base_position)]
    return cast(Tuple[float, float, float], split_position)
