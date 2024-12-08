from typing import List

from smks_core.logging import LOGGER
from smks_core.pymonk.exceptions import NoMirrorLimbError
from smks_core.pymonk.limbs.limb import Limb
from smks_core.pymonk.limbs.settings.tools import (is_custom_build_type,
                                                   get_limb_settings_names)
from smks_core.python.time import measure_elapsed_time


def validate_limb_label(limb_label):
    if '.' in limb_label:
        raise ValueError(f'Expected a limb_label like arm, spine or belt, '
                         f'got: {limb_label}.')

def validate_build_type(build_type: str):
    if build_type not in get_limb_settings_names():
        raise ValueError(f'Expected a valid build_type, got: {build_type}.')


def get_build_type_from_limb_label(limb_label: str) -> str:
    """
    Args:
        limb_label: 'arm', 'spine', 'whatever'

    Returns:
        limb_label if it matches a body or facial limb_type, or return custom:
        e.g.: 'arm' > 'arm', 'spine' > 'spine', 'belt' > 'custom'
    """
    validate_limb_label(limb_label)
    is_custom = is_custom_build_type(limb_label)
    LOGGER.info(f'is_custom: {is_custom}')
    if is_custom:
        build_type = 'custom'
    else:
        build_type = limb_label
    LOGGER.info(f'result: {build_type}')
    validate_build_type(build_type)
    return build_type


@measure_elapsed_time
def filter_limbs(limbs: List[Limb],
                 limb_label: str,
                 build_type: str,  # TODO - ADD build_type recognition
                 side: str=None,
                 increment: int=None,
                 namespace: str=None) -> List[Limb]:
    """

    Args:
        limbs: list of limbs
        limb_label: limb label
        build_type: build type
        side: limbs side name
        increment: limbs increment (when more than one of the same type)
        namespace: limbs namespace

    Returns:
        A list of MayaLimb instances with the given limb_type
    """
    limbs_of_type = []
    for limb in limbs:
        if all([limb.matches_label(limb_label),
                limb.matches_side(side),
                limb.matches_increment(increment),
                limb.matches_namespace(namespace)]):
            limbs_of_type.append(limb)
    return limbs_of_type
