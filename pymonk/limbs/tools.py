from typing import List

from smks_core.logging import LOGGER
from smks_core.maya.naming_conventions.sides import get_mirror_side_name
from smks_core.pymonk.exceptions import NoMirrorLimbError
from smks_core.pymonk.limbs.limb import Limb
from smks_core.pymonk.limbs.settings.tools import (is_custom_build_type,
                                                   get_limb_settings_names)
from smks_core.python.dicts import print_dict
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

def get_mirror_limb(limb: Limb, ignore_increment: bool=False) -> Limb:
    """
    Return a limb with the same type and increment as self, but the
    opposite side. If given pymel limbs is center sided, returns None.
    Args:
        limb: limb
        ignore_increment: True if increment should match of False.

    Returns:
        mirror pymel limb instance.
    Raises:
        NoMirrorLimbError: if no mirror LimbModel could be found.
        IndexError: if more than 1 mirror LimbModel has been found.
    """
    kwargs = {'limb_label': limb.limb_label,
              'build_type': limb.build_type,
              'side': get_mirror_side_name(limb.side),
              'increment': None if ignore_increment else limb.increment,
              'namespace': limb.namespace}
    print_dict(kwargs, 'kwargs')
    mirror_limbs = filter_limbs(**kwargs)
    if not mirror_limbs:
        raise NoMirrorLimbError(f'Could not find any mirror limb from {limb}.')
    if len(mirror_limbs) > 1:
        raise IndexError(f'Expected only 1 mirror limb, got '
                         f'{len(mirror_limbs)}')
    mirror_child = mirror_limbs[0]
    return mirror_child


def get_mirror_parent(limb: Limb) -> Limb:
    """
    Args:
        limb:

    Returns:
        Mirror PymelLimb with similar attribute settings but opposite side.
    """
    if limb.is_sided:
        try:
            return get_mirror_limb(limb)
        except NoMirrorLimbError as e:
            LOGGER.warning(str(e))
            return get_mirror_limb(limb, ignore_increment=True)
    else:
        return limb
