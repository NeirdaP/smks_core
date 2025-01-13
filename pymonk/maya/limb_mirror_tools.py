from smks_core.logging import LOGGER
from smks_core.maya.naming_conventions.enums import SupaSide
from smks_core.pymonk.exceptions.limbs.limb import LimbSideError

from smks_core.pymonk.maya.maya_limbs.maya_limb import MayaLimb

from smks_core.python.object_types import check_type


def _check_mirror_parent_side(mirror_parent: MayaLimb, mirror_side: SupaSide):
    LOGGER.info(f'Checking if mirror_parent {mirror_parent} is of side: '
                f'{mirror_side}.')
    if mirror_parent.is_sided:
        parent_side = mirror_parent.side
        if parent_side != mirror_side:
            raise LimbSideError(f'Expected a mirror_parent from side: '
                                f'{mirror_side}, got: {parent_side}.')


def check_mirror_parent(mirror_parent: MayaLimb, mirror_side: SupaSide):
    check_type(mirror_parent, MayaLimb)
    _check_mirror_parent_side(mirror_parent, mirror_side)
