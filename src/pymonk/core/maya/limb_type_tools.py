from typing import Union

from smks_core.src.logging.singletons import LOGGER
from smks_core.src.pymonk.core.exceptions.limbs.limb import (
    TooManyLimbsError)
from smks_core.src.pymonk.core.maya.maya_limb_models.hierarchy import (
    get_parent_limb_model)
from smks_core.src.pymonk.core.maya.maya_limb_models.maya_limb_model import (
    MayaLimbModel)
from smks_core.src.pymonk.core.maya.maya_limb_models.attributes import (
    get_build_type_from_limb_model)
from smks_core.src.pymonk.core.maya.maya_limb_models.utils import (
    get_selected_limb_models, get_limb_models_of_build_type,
    filter_limb_models)
from smks_core.src.pymonk.core.maya.maya_limbs.maya_eye_limb import MayaEyeLimb

from smks_core.src.pymonk.core.maya.maya_limbs.maya_limb import MayaLimb
from smks_core.src.pymonk.core.maya.maya_limbs.maya_limb_type_registry import (
    get_limb_type_from_build_type)
from smks_core.src.pymonk.core.maya.maya_limbs.maya_root_limb import (
    MayaRootLimb)
from smks_core.src.python.maths.vectors.data_formats import Vector2
from smks_core.src.python.object_types import check_type


def get_maya_limb_from_model(limb_model: MayaLimbModel) \
        -> Union[MayaRootLimb, MayaEyeLimb, MayaLimb]:
    check_type(limb_model, MayaLimbModel, 'limb_model')
    build_type = get_build_type_from_limb_model(limb_model)
    limb_type = get_limb_type_from_build_type(build_type)
    if limb_type is None:
        limb_type = MayaLimb

    limb = limb_type(limb_model)
    if isinstance(limb, (list, tuple)):
        raise ValueError(f'Expected a single Limb, got: {limb}')

    return limb


def get_selected_limbs():
    LOGGER.info('Getting selected limbs...')
    selected_limbs = [get_maya_limb_from_model(_) for _ in
                      get_selected_limb_models()]
    LOGGER.info(f'selected_limbs: {selected_limbs}')
    return selected_limbs


def get_parent_position(limb_model: MayaLimbModel) -> Vector2:
    """
    Only local offset should be stored, because of hierarchical coordinate
    system.
    Args:
        limb_model:

    Returns:
        Relative position (graph offset)

    """
    parent_limb_model = get_parent_limb_model(limb_model)
    if not parent_limb_model:
        return Vector2(0, 0)
    parent_limb = get_maya_limb_from_model(parent_limb_model)
    return parent_limb.graph_position


def get_limbs_of_build_type(limb_type: str, side: str = None,
                           increment: int = None,
                           cached_limb_models: list = None,
                           ignore_referenced: bool = None):
    limb_models = get_limb_models_of_build_type(
            limb_type, side=side, increment=increment,
            cached_limb_models=cached_limb_models,
            ignore_referenced=ignore_referenced)

    return [get_maya_limb_from_model(_) for _ in limb_models]


def get_maya_limb_of_build_type(build_type: str):
    """
    Get the head limb through the filter_limb method, and returns its first
    fk anim controller.
    Args:
        build_type:

    Returns:

    """
    filtered_limb_models = filter_limb_models(build_type=build_type)
    amount = len(filtered_limb_models)
    if not amount == 1:
        raise TooManyLimbsError(f'Expected exactly 1 {build_type} limb, '
                                f'got {amount}: {filtered_limb_models}.')
    return get_maya_limb_from_model(filtered_limb_models[0])
