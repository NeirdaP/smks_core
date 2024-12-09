from typing import Tuple, List

from smks_core.logging import LOGGER
from smks_core.maya.nodes.dag.hierarchy import get_hierarchy_depth
from smks_core.pymonk.enums.pymonk_enum import PymonkEnum
from smks_core.pymonk.exceptions import RootTypeError, NoMirrorLimbError
from smks_core.pymonk.limbs.enums import BuildType
from smks_core.pymonk.limbs.settings.limb_settings import LimbSettings
from smks_core.pymonk.limbs.settings.tools import get_default_limb_settings
from smks_core.pymonk.limbs.tools import filter_limbs
from smks_core.pymonk.maya.maya_limb_models.maya_limb_model import (
    MayaLimbModel)
from smks_core.pymonk.maya.maya_limb_models.maya_limb_model_manager import (
    MayaLimbModelManager)
from smks_core.pymonk.maya.maya_limb_models.maya_limb_model_tools import (
    get_limb_models)
from smks_core.pymonk.maya.maya_limbs.maya_limb import MayaLimb
from smks_core.pymonk.maya.maya_limbs.maya_limb_type_registry import (
    get_limb_type_from_build_type, get_limb_type_from_limb_model)
from smks_core.pymonk.maya.maya_limbs.maya_root_limb import MayaRootLimb
from smks_core.python.object_types import check_type


def get_maya_limb(
        limb_model=None,
        build_type: BuildType =None,
        limb_label: str=None,
        asset_name=None,
        limb_settings: LimbSettings=None,
        parent: MayaLimb=None,
        position: Tuple[float, float, float]=None,
        naming_convention_name: str=None) -> MayaLimb:
    LOGGER.info(f'asset_name: {asset_name}')

    manager = MayaLimbModelManager()

    if build_type:
        build_type = str(build_type.value)
        if limb_label is None:
            limb_settings = get_default_limb_settings(build_type)

    if asset_name:
        limb_settings.asset_name = asset_name

    limb_model = manager.get_limb_model(
            limb_model=limb_model,
            build_type=build_type,
            limb_settings=limb_settings,
            naming_convention_name=naming_convention_name)
    check_type(limb_model, MayaLimbModel)

    limb_type = get_limb_type_from_build_type(build_type)
    limb = limb_type(limb_model)
    check_type(limb, MayaLimb)

    limb.initialize(limb_settings)  # initialize limb from limb_settings

    check_type(limb.model, MayaLimbModel)

    if parent:
        limb.parent = parent
        check_type(limb.model, MayaLimbModel)
        limb.attribute.set_model_position(position=position)

    return limb

def get_all_limbs(ignore_referenced: bool=None) -> List[MayaLimb]:
    maya_limb_models = get_limb_models(ignore_referenced=ignore_referenced)
    limbs = []
    for model in maya_limb_models:
        try:
            limb = MayaLimb(model)
            limbs.append(limb)
        except RootTypeError as e:
            limb = MayaRootLimb(model)
            limbs.append(limb)
    return limbs


def sort_limbs(limbs: List[MayaLimb]) -> list:
    """
    Sorts a list of Maya transforms by their hierarchy depth.
    Transforms with fewer ancestors (higher up in the hierarchy) appear
    first.
    Args:
        limbs: list of MayaLimbs

    Returns: sorted list of MayaLimbs based on their ascending global index
    """
    # Create a list of tuples (transform, depth)
    transform_depth_pairs = []
    for limb in limbs:
        depth = get_hierarchy_depth(f'{limb.model}')
        global_index = limb.global_index
        transform_depth_pairs.append((limb, depth, global_index))

    # Sort based on the depth (the second element of the tuple)
    sorted_transforms = sorted(transform_depth_pairs,
                               key=lambda pair: (pair[1], pair[2]))

    # Return only the transforms (first element of each tuple) in sorted
    # order
    return [transform for transform, depth, index in sorted_transforms]


def get_limb_parent(limb: MayaLimb):
    parent_model = limb.hierarchy.get_parent_model()
    if parent_model is None:
        return None
    limb_type = get_limb_type_from_limb_model(parent_model)
    if limb_type is None:
        limb_type = MayaLimb

    parent_limb = limb_type(parent_model)
    return parent_limb


def set_limb_parent(limb: MayaLimb, parent: MayaLimb):
    limb.hierarchy.set_parent(parent.model)


def is_followed_by(limb: MayaLimb, parent: MayaLimb) -> bool:
    """
    Args:
        limb: Limb instance
        parent: Limb instance

    Returns:
        True if limb follows self, or False.
    """
    return f'{limb.model}' in parent.follower_names


def limb_is_followed(limb) -> bool:
    parent = get_limb_parent(limb)
    if parent:
        return is_followed_by(limb, parent)
    return False


def get_edge_color(limb: MayaLimb) -> str:
    if limb_is_followed(limb):
        return PymonkEnum.YELLOW
    return PymonkEnum.GREY


def get_mirror_parent(limb) -> MayaLimb:
    """
    Args:

    Returns:
        Mirror PymelLimb with similar attribute settings but opposite side.
    """
    parent = get_limb_parent(limb)
    if parent.is_sided:
        try:
            return parent.get_mirror_limb()
        except NoMirrorLimbError as e:
            LOGGER.warning(str(e))
            return parent.get_mirror_limb(ignore_increment=True)
    else:
        return limb


def get_first_parent_limb_of_type(limb: MayaLimb, sought_type: str,
                                  recursive: bool=True) -> MayaLimb:
    """
    Return the first pymel_limbs instance of sought_type (assuming there
    is one.)
    Args:
        limb:
        sought_type: build type name.
        recursive: defaults to True.

    Returns:
        MayaLimb instance
    """
    if limb.build_type == sought_type:
        return limb
    if recursive:
        parent = get_limb_parent(limb)
        return get_first_parent_limb_of_type(parent, sought_type, recursive)


def recursively_get_root_limb(limb: MayaLimb) -> MayaRootLimb:
    """

    Args:
        limb:

    Returns:
        highest limbs of type root of the chain (Bottom-up method).
    """
    check_type(limb, MayaLimb, 'limb')
    if limb.is_root:
        assert get_limb_parent(limb) is None
        return MayaRootLimb(limb.model)
    parent = get_limb_parent(limb)
    return recursively_get_root_limb(parent)


def get_maya_limb_of_type(limb_type: str):
    """
    Get the head limb through the filter_limb method, and returns its
    first fk anim controller.
    :return:
    """
    filtered_limbs = filter_limbs(get_all_limbs(),
                                  limb_label=limb_type,
                                  build_type=limb_type)
    assert len(filtered_limbs) == 1, ('Expected only 1 head limb, '
                                      f'got: {filtered_limbs}.')
    head_limb = filtered_limbs[0]
    return head_limb