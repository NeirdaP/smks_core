from typing import Optional

from smks_core.pymonk.assets.maya.limbs.settings.body_limbs import Root
from smks_core.pymonk.assets.maya.limbs.settings.limb_settings import (
    LimbSettings)
from smks_core.pymonk.assets.maya.limbs.settings.limb_settings_registry\
    import LimbSettingsRegistry
from smks_core.pymonk.enums.pymonk_enum import PymonkEnum


def get_limb_settings(build_type: str,
                      limb_label: Optional[str] = None) -> LimbSettings:
    return LimbSettingsRegistry.get_limb_settings(build_type, limb_label)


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
