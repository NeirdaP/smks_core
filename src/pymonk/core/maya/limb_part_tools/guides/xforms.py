from collections import OrderedDict
from typing import List, Tuple, cast

from pymel import core as pm
from pymel.core.nodetypes import Transform

from smks_core.src.logging.singletons import LOGGER
from smks_core.src.maya.maths.constants import MIRROR_VECTOR

from smks_core.src.maya.nodes.xforms.cmds import (get_world_matrix,
                                                  set_world_matrix)
from smks_core.src.maya.nodes.xforms.joints.joints import get_joint_radius
from smks_core.src.pymonk.core.maya.limb_hierarchy_tools import (
    get_children_limbs)

from smks_core.src.pymonk.core.maya.maya_limbs.maya_limb import MayaLimb
from smks_core.src.python.maths.vectors.data_formats import Vector3


def _get_limb_guide_settings(limb: MayaLimb):
    settings_dict = OrderedDict()
    for guide in limb.guide_names_for_placement:
        settings_dict[guide] = get_world_matrix(guide)
    for guide_joint in limb.guide_joint_names:
        settings_dict[guide_joint] = get_joint_radius(guide_joint)
    # TODO - Add followers connections ? (lost when rebuilding guides)
    return settings_dict


def get_guides_matrices_recursive(limb: MayaLimb):
    """
    Retrieve a dictionary containing world matrices or joint radii for
    guides and guide joints.

    Args:
        limb:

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
    settings_dict = _get_limb_guide_settings(limb)
    for child in get_children_limbs(limb):
        settings_dict.update(get_guides_matrices_recursive(child))
    return settings_dict


def get_guide_names_for_placement_recursive(limb: MayaLimb) -> List[str]:
    """
    Args:
        limb: MayaLimb instance

    Returns:
        List of guides for placement (base, tip, up, splits) from given limb
        extended to all children.
    """
    guide_names_for_placement = limb.guide_names_for_placement
    LOGGER.info(f'guide_names_for_placement: {guide_names_for_placement}')
    for child in get_children_limbs(limb):
        guide_names_for_placement.extend(
                get_guide_names_for_placement_recursive(child))
        LOGGER.info(f'guide_names_for_placement: {guide_names_for_placement}')
    LOGGER.info(f'guide_names_for_placement: {guide_names_for_placement}')
    return guide_names_for_placement


def get_guide_joints_recursive(limb: MayaLimb) -> List[str]:
    """
    Args:
        limb: MayaLimb instance

    Returns:
        List of guide_joints from given limb extended to all children.
    """
    guide_joint_names = limb.guide_joint_names
    for child in get_children_limbs(limb):
        guide_joint_names.extend(get_guide_joints_recursive(child))
    LOGGER.info(f'guide_joint_names: {guide_joint_names}')
    return guide_joint_names


def restore_guides_placement(guide_names: List[str], matrix_dict: OrderedDict):
    for guide_name in guide_names:
        matrix = matrix_dict.get(guide_name)
        if matrix:
            set_world_matrix(guide_name, matrix)


def mirror_guide_xforms(guide: Transform, mirror_guide: Transform,
                        mirror_vector: Vector3=MIRROR_VECTOR):
    LOGGER.debug(f'Mirroring guide: {guide} -> mirror_guide: {mirror_guide}')

    source_position = pm.xform(guide, q=True, ws=True, t=True)
    pm.xform(mirror_guide, ws=True,
             t=[a * b for a, b in zip(source_position, mirror_vector)])
    mirror_guide.radius.set(guide.radius.get())

    # DIRTY FIX - TODO -> Fix
    try:

        mirror_guide.rotate.set(0, 0, 0)
    except Exception as e:
        LOGGER.warning(str(e))

    try:
        mirror_guide.scale.set(1, 1, 1)
    except Exception as e:
        LOGGER.warning(str(e))


def copy_guide_xforms(guide: Transform, mirror_guide: Transform):
    LOGGER.debug(f'Copying guide: {guide} -> mirror_guide: {mirror_guide}')
    source_matrix = pm.xform(guide, q=True, ws=True, t=True)
    pm.xform(mirror_guide, ws=True, t=source_matrix)
    mirror_guide.radius.set(guide.radius.get())


def connect_guides_xforms_to_mirror_guides(guides, mirror_guides):
    # assume mirror guides are in a -1 scale hierarchy and can have the
    # same local transforms than source guide.
    for guide, mirror_guide in zip(guides, mirror_guides):
        guide.t.connect(mirror_guide.t)
        guide.r.connect(mirror_guide.r)
        guide.s.connect(mirror_guide.s)


def mirror_guides_xforms(
        guides: List[Transform], mirror_guides: List[Transform],
        mirror_vector: Vector3=MIRROR_VECTOR):
    LOGGER.info(f'guides: {guides}')
    LOGGER.info(f'mirror_guides: {mirror_guides}')
    LOGGER.info(f'mirror_vector: {mirror_vector}')
    for guide, mirror_guide in zip(guides, mirror_guides):
        mirror_guide_xforms(guide, mirror_guide, mirror_vector=mirror_vector)


def copy_guides_xforms(guides: List[Transform], mirror_guides: List[Transform]):
    LOGGER.info(f'guides: {guides}')
    LOGGER.info(f'mirror_guides: {mirror_guides}')
    for guide, mirror_guide in zip(guides, mirror_guides):
        copy_guide_xforms(guide, mirror_guide)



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
