from smks_core.src.logging import LOGGER
from smks_core.src.maya.naming_conventions.sides import SideName
from smks_core.src.pymonk.core.exceptions.limbs.limb import LimbSideError

from smks_core.src.pymonk.core.maya.maya_limbs.maya_limb import MayaLimb

from smks_core.src.python.object_types import check_type


def _check_mirror_parent_side(mirror_parent: MayaLimb, mirror_side: SideName):
    LOGGER.info(f'Checking if mirror_parent {mirror_parent} is of side: '
                f'{mirror_side}.')
    if mirror_parent.is_sided:
        parent_side = mirror_parent.side
        if parent_side != mirror_side:
            raise LimbSideError(f'Expected a mirror_parent from side: '
                                f'{mirror_side}, got: {parent_side}.')


def check_mirror_parent(mirror_parent: MayaLimb, mirror_side: SideName):
    check_type(mirror_parent, MayaLimb)
    _check_mirror_parent_side(mirror_parent, mirror_side)


def limb_is_valid_for_mirror(limb: MayaLimb,
                              from_side: SideName.LEFT) -> bool:
    LOGGER.info(f'from_side: {from_side}')
    valid = (limb.is_sided and limb.side == from_side
             or limb.limb_sides == 3)
    if not valid:
        LOGGER.info(f'Limb {limb} is not valid for mirror.')
    return valid
