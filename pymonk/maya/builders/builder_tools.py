from typing import List, Optional, Tuple, cast, Union

import pymel.core as pm
from pymel.core.nodetypes import Transform

from smks_core.logging import LOGGER
from smks_core.maya.nodes.attributes.attribute_types import DoubleAttr
from smks_core.maya.nodes.attributes.tools import add_model_attribute
from smks_core.maya.nodes.types.enums import MayaDgType
from smks_core.maya.nodes.xforms.api.matrices import get_left_handed_matrix
from smks_core.maya.nodes.xforms.cmds import get_world_matrix
from smks_core.pymonk.exceptions.limbs.guides import (NoGuidesError,
                                                      GuidesMismatchError)
from smks_core.pymonk.maya.constants import MIRROR_VECTOR
from smks_core.pymonk.maya.maya_limbs.maya_limb import MayaLimb
from smks_core.python.math_enums import Operation


def get_guide_memory(
        guides_memory: List[Transform], i: int) -> Optional[Transform]:
    try:
        return guides_memory[i]
    except IndexError as e:
        LOGGER.debug(str(e))
        return None


def get_mirror_guide(guide: Transform, mirror_guide: Transform,
                     mirror_vector: Tuple[int, int , int]=MIRROR_VECTOR):
    LOGGER.debug(f'Mirroring guide: {guide} -> mirror_guide: {mirror_guide}')

    source_position = pm.xform(guide, q=True, ws=True, t=True)
    pm.xform(mirror_guide, ws=True,
             t=[a * b for a, b in zip(source_position, mirror_vector)])
    mirror_guide.radius.set(guide.radius.get())


def get_mirror_guides(guides: List[Transform], mirror_guides: List[Transform],
                      mirror_vector: Tuple[int, int, int]=MIRROR_VECTOR):
    LOGGER.info(f'guides: {guides}')
    LOGGER.info(f'mirror_guides: {mirror_guides}')
    LOGGER.info(f'mirror_vector: {mirror_vector}')
    for guide, mirror_guide in zip(guides, mirror_guides):
        get_mirror_guide(guide, mirror_guide, mirror_vector=mirror_vector)


def get_node_type_from_operation(operation: Operation) -> MayaDgType:
    if operation is Operation.ADD:
        return MayaDgType.ADD_DOUBLE_LINEAR
    elif operation is operation.MULT:
        return MayaDgType.MULT_DOUBLE_LINEAR
    raise RuntimeError(f'Unexpected operation: {operation}.')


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

def check_guides_amount(source_guides: List[Transform],
                        destination_guides: List[Transform]):
    """

    Args:
        source_guides:
        destination_guides:

    Raises:
        GuidesMismatchError: if the amount of source and destination
        guides are different.
    """
    source_guides_amount = len(source_guides)
    destination_guides_amount = len(destination_guides)
    if source_guides_amount != destination_guides_amount:
        raise GuidesMismatchError(
                f'source {source_guides_amount} and destination '
                f'{destination_guides_amount} guides do not have the same '
                f'amount.')


def get_limb_guides(limb: MayaLimb) -> Optional[List[Transform]]:
    try:
        source_guides = limb.get_guides_for_placement()
        if source_guides:
            return source_guides
        LOGGER.warning(f'Limb {limb} has no guides.')
        return None
    except NoGuidesError as e:
        LOGGER.warning(str(e))
        return None


def get_auto_orient_weight_attr(attr_holder, ln, dv=0.3):
    attr_model = DoubleAttr(f'{ln}_auto_orient', min_value=0, max_value=1,
                            dv=dv, keyable=True)
    blend_attr = add_model_attribute(f'{attr_holder}', attr_model)
    return blend_attr


def get_left_handed_matrix_from_transform(transform: Transform):
    matrix = get_world_matrix(f'{transform}')
    return get_left_handed_matrix(matrix)
