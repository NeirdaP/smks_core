from enum import Enum
from typing import Tuple, List

from smks_core.logging import LOGGER
from smks_core.maya.naming_conventions.sides import get_mirror_side_name
from smks_core.maya.nodes.dag.hierarchy import get_hierarchy_depth
from smks_core.pymonk.enums.pymonk_enum import PymonkEnum
from smks_core.pymonk.exceptions import RootTypeError, NoMirrorLimbError
from smks_core.pymonk.limbs.settings.limb_settings import LimbSettings
from smks_core.pymonk.limbs.settings.tools import get_limb_settings
from smks_core.pymonk.limbs.tools import filter_limbs
from smks_core.pymonk.maya.maya_limb_models.maya_limb_model import \
    MayaLimbModel
from smks_core.pymonk.maya.maya_limb_models.maya_limb_model_manager import (
    MayaLimbModelManager)
from smks_core.pymonk.maya.maya_limb_models.maya_limb_model_tools import (
    get_limb_models, filter_limb_models)
from smks_core.pymonk.maya.maya_limbs.maya_eye_limb import MayaEyeLimb
from smks_core.pymonk.maya.maya_limbs.maya_limb import MayaLimb
from smks_core.pymonk.maya.maya_limbs.maya_root_limb import MayaRootLimb
from smks_core.python.object_types import check_type


class BuildType(Enum):
    ROOT = PymonkEnum.ROOT
    EYE = PymonkEnum.EYE


def get_limb_type_from_build_type(build_type: BuildType):
    if build_type is BuildType.ROOT:
        return MayaRootLimb
    elif build_type is BuildType.EYE:
        return MayaEyeLimb
    else:
        return MayaLimb

def get_maya_limb(
        limb_model=None,
        build_type: BuildType=None,
        limb_label: str=None,
        asset_name=None,
        limb_settings: LimbSettings=None,
        parent: MayaLimb=None,
        position: Tuple[float, float, float]=None,
        naming_convention_name: str=None) -> MayaLimb:
    manager = MayaLimbModelManager()

    if build_type:
        build_type = str(build_type.value)
        if limb_label is None:
            limb_settings = get_limb_settings(build_type)

    limb_model = manager.get_limb_model(
            limb_model=limb_model,
            build_type=build_type,
            limb_settings=limb_settings,
            asset_name=asset_name,
            naming_convention_name=naming_convention_name)

    limb_type = get_limb_type_from_build_type(build_type)
    check_type(limb_model, MayaLimbModel)
    limb = limb_type(limb_model)
    limb.initialize(limb_settings)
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
