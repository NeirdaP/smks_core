from typing import List

from smks_core.logging import LOGGER
from smks_core.pymonk.maya.maya_limb import MayaLimb
from smks_core.pymonk.maya.maya_limb_model_tools import get_limb_models
from smks_core.python.time import measure_elapsed_time


@measure_elapsed_time
def filter_limbs(limb_label: str,
                 build_type: str,  # TODO - ADD build_type recognition
                 side: str=None,
                 increment: int=None,
                 namespace: str=None) -> List[MayaLimb]:
    """

    Args:
        limb_label: limb label
        build_type: build type
        side: limbs side name
        increment: limbs increment (when more than one of the same type)
        namespace: limbs namespace

    Returns:
        A list of MayaLimb instances with the given limb_type
    """
    LOGGER.info('Filtering limbs...')
    LOGGER.info(f'limb_label: {limb_label}')
    LOGGER.info(f'build_type: {build_type}')
    LOGGER.info(f'side: {side}')
    LOGGER.info(f'increment: {increment}')
    LOGGER.info(f'namespace: {namespace}')
    limbs_of_type = []
    all_limbs = map(MayaLimb, get_limb_models())
    for limb in all_limbs:
        if all([limb.attribute.matches_label(limb_label),
                limb.attribute.matches_side(side),
                limb.attribute.matches_increment(increment),
                limb.attribute.matches_namespace(namespace)]):
            limbs_of_type.append(limb)
    return limbs_of_type