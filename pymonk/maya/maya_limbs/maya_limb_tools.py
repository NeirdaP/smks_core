from enum import Enum
from typing import Tuple

from smks_core.maya.naming_conventions.constants import (
    DEFAULT_NAMING_CONVENTION_NAME)
from smks_core.pymonk.enums.pymonk_enum import PymonkEnum
from smks_core.pymonk.limbs.settings.limb_settings import LimbSettings
from smks_core.pymonk.maya.maya_limb_models.maya_limb_model_manager import (
    MayaLimbModelManager)
from smks_core.pymonk.maya.maya_limbs.maya_eye_limb import MayaEyeLimb
from smks_core.pymonk.maya.maya_limbs.maya_limb import MayaLimb
from smks_core.pymonk.maya.maya_limbs.maya_root_limb import MayaRootLimb


class BuildType(Enum):
    ROOT = PymonkEnum.ROOT
    EYE = PymonkEnum.EYE


def get_limb_type_from_build_type(build_type: BuildType):
    if build_type is BuildType.ROOT:
        return MayaRootLimb
    elif build_type is BuildType.EYE:
        return MayaEyeLimb
    else:
        return MayaLimb

def get_maya_limb(
        limb_model=None,
        build_type: BuildType=None,
        limb_label: str=None,
        asset_name=None,
        limb_settings: LimbSettings=None,
        parent: MayaLimb=None,
        position: Tuple[float, float, float]=None,
        naming_convention_name: str=None) -> MayaLimb:
    manager = MayaLimbModelManager()

    if build_type:
        build_type = str(build_type.value)

    limb_model = manager.get_limb_model(
            limb_model=limb_model,
            build_type=build_type,
            limb_settings=limb_settings,
            asset_name=asset_name,
            naming_convention_name=naming_convention_name)

    limb_type = get_limb_type_from_build_type(build_type)
    limb = limb_type(limb_model)

    if parent:
        limb.parent = parent
        limb.attribute.set_model_position(position=position)

    return limb