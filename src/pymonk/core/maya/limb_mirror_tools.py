from smks_core.src.logging.singletons import LOGGER
from smks_core.src.maya.maths.constants import MIRROR_VECTOR
from smks_core.src.maya.naming_conventions.sides import SideName
from smks_core.src.pymonk.core.exceptions.limb_models import (
    MirrorLimbModelError)
from smks_core.src.pymonk.core.exceptions.limbs.limb import LimbSideError

from smks_core.src.pymonk.core.maya.maya_limbs.maya_limb import MayaLimb

from smks_core.src.python.object_types import check_type


# region Public Functions
def check_mirror_parent(mirror_parent: MayaLimb, mirror_side: SideName):
    check_type(mirror_parent, MayaLimb)
    _check_mirror_parent_side(mirror_parent, mirror_side)


def mirror_limb_is_valid(limb, mirror_limb: MayaLimb) -> bool:
    _check_mirror_limb_model(limb, mirror_limb)  # TODO - Stop using for Perf.
    return mirror_limb.auto_mirror


def mirror_aim_vector(limb: MayaLimb, mirror_limb: MayaLimb):
    """
    Mirrors the mirror limb's direction based on:
     - source limb's direction
     - mirror_limb.left_handed state
    Args:
        limb:
        mirror_limb:

    Returns:

    """
    limb_aim_vector = limb.aim_vector
    LOGGER.info(f'limb_aim_vector: {limb_aim_vector}')
    limb_up_vector = limb.up_vector
    LOGGER.info(f'limb_up_vector: {limb_up_vector}')
    if mirror_limb.left_handed:
        mirrored_aim_vector = limb_aim_vector
        mirrored_up_vector = limb_up_vector
    else:
        mirrored_aim_vector = limb_aim_vector.hadamard_product(MIRROR_VECTOR)
        mirrored_up_vector = limb_up_vector.hadamard_product(MIRROR_VECTOR)
    LOGGER.info(f'mirrored_direction: {mirrored_aim_vector}')
    LOGGER.info(f'mirrored_direction: {mirrored_up_vector}')
    mirror_limb.aim_vector = mirrored_aim_vector
    mirror_limb.up_vector = mirrored_up_vector
    LOGGER.info(f'mirror_limb.aim_vector: {mirror_limb.aim_vector}')
    LOGGER.info(f'mirror_limb.up_vector: {mirror_limb.up_vector}')
# endregion


# region Private Functions
def _check_mirror_parent_side(mirror_parent: MayaLimb, mirror_side: SideName):
    LOGGER.info(f'Checking if mirror_parent {mirror_parent} is of side: '
                f'{mirror_side}.')
    if mirror_parent.is_sided:
        parent_side = mirror_parent.side
        if parent_side != mirror_side:
            raise LimbSideError(f'Expected a mirror_parent from side: '
                                f'{mirror_side}, got: {parent_side}.')


def limb_is_valid_for_mirror(limb: MayaLimb,
                             from_side: SideName.LEFT) -> bool:
    """?Unused?"""
    LOGGER.info(f'from_side: {from_side}')
    valid_side = (limb.is_sided and limb.side == from_side
             or limb.limb_sides == 3)
    auto_mirror = limb.auto_mirror
    valid = valid_side and auto_mirror
    if not valid:
        LOGGER.info(f'Limb {limb} is not valid for mirror.')
    return valid


def _check_mirror_limb_model(limb: MayaLimb, mirror_limb: MayaLimb):
    """
    Args:
        mirror_limb:

    Raises:
        MirrorLimbModelError: if mirror_limb and self.Limb have the same
        MayaLimbModel.
    """
    limb_model = limb.model
    mirror_limb_model = mirror_limb.model
    if mirror_limb_model == limb_model:
        raise MirrorLimbModelError(
                f'Expected a mirror_limb.model different from self.model '
                f'({limb_model}), got: {mirror_limb_model}.')
# endregion
