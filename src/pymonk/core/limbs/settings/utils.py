from typing import Optional

from smks_core.src.logging.singletons import LOGGER
from smks_core.src.linguistics.naming_conventions.sides import SideName
from smks_core.src.pymonk.core.limbs.settings.body_limbs import Root
from smks_core.src.pymonk.core.limbs.settings.limb_settings import LimbSettings
from smks_core.src.pymonk.core.limbs.settings.limb_settings_registry import (
    LimbSettingsRegistry)


def get_default_limb_settings(
        build_type: str, limb_label: Optional[str] = None) -> LimbSettings:
    return LimbSettingsRegistry.get_limb_settings(build_type, limb_label)


def get_limb_settings(build_type: str, limb_label=None,
                      global_index: Optional[int]=None) -> LimbSettings:
    """
    Args:
        build_type: limb build_type name string
        global_index: optional global index integer (for creation mostly)

    Returns:
        BaseLimb instance, based on given limb_type name.
    """
    if limb_label:
        limb_settings = get_default_limb_settings(build_type,
                                                  limb_label=limb_label)
    else:
        limb_settings = get_default_limb_settings(build_type)

    if global_index is not None:
        limb_settings.global_index = global_index
    return limb_settings


def get_mirror_limb_settings(limb_settings: LimbSettings,
                             mirror_side: SideName):
    LOGGER.info(f'child_limb_settings.segments 1: {limb_settings.segments}')
    LOGGER.info(f'child_limb_settings.segments 2: {limb_settings.segments}')
    limb_settings.set_side(mirror_side)
    return limb_settings


def get_root_limb_settings_from_name(name) -> LimbSettings:
    limb_settings = Root()
    limb_settings.asset_name = name
    return limb_settings


def get_limb_settings_names():
    return LimbSettingsRegistry.get_names()


def get_limb_settings_types():
    return LimbSettingsRegistry.limb_types()


def is_custom_build_type(build_type):
    return build_type not in LimbSettingsRegistry.non_custom_type_names()
