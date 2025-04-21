from typing import Union

from smks_core.src.logging import LOGGER
from smks_core.src.pymonk.core.maya.maya_limb_models.hierarchy import \
    get_parent_limb_model
from smks_core.src.pymonk.core.maya.maya_limb_models.maya_limb_model import (
    MayaLimbModel)
from smks_core.src.pymonk.core.maya.maya_limb_models.attributes import (
    get_build_type_from_limb_model)
from smks_core.src.pymonk.core.maya.maya_limb_models.utils import \
    get_selected_limb_models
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
    parent_limb = get_maya_limb_from_model(parent_limb_model)
    if parent_limb:
        return parent_limb.graph_position
    return Vector2(0, 0)
