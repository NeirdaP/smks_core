from smks_core.logging import LOGGER
from smks_core.pymonk.assets.maya.limbs.settings.tools import (
    is_custom_build_type, get_limb_settings_names)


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
