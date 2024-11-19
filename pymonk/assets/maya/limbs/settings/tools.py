from typing import Optional

from smks_core.pymonk.assets.maya.limbs.settings.limb_settings import (
    LimbSettings)
from smks_core.pymonk.assets.maya.limbs.settings.limb_settings_registry\
    import LimbSettingsRegistry


def get_limb_settings(build_type: str,
                      limb_label: Optional[str] = None) -> LimbSettings:
    return LimbSettingsRegistry.get_limb_settings(build_type, limb_label)


def get_limb_settings_names():
    return LimbSettingsRegistry.get_names()


def get_limb_settings_types():
    return LimbSettingsRegistry.limb_types()


def is_custom_build_type(build_type):
    return build_type not in LimbSettingsRegistry.non_custom_type_names()
