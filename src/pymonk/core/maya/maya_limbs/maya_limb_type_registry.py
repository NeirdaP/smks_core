from typing import Union, Type, Optional

from smks_core.src.pymonk.core.maya.maya_limb_models.maya_limb_model import (
    MayaLimbModel)
from smks_core.src.pymonk.core.maya.maya_limb_models.attributes import \
    get_build_type_from_limb_model
from smks_core.src.pymonk.core.maya.maya_limbs.maya_eye_limb import MayaEyeLimb
from smks_core.src.pymonk.core.limbs.enums import BuildType
from smks_core.src.pymonk.core.maya.maya_limbs.maya_root_limb import MayaRootLimb


def get_limb_type_from_build_type(build_type: Union[BuildType, str]):
    if build_type is BuildType.ROOT or build_type == BuildType.ROOT.value:
        return MayaRootLimb
    elif build_type is BuildType.EYE or build_type == BuildType.EYE.value:
        return MayaEyeLimb
    else:
        return None


def get_limb_type_from_limb_model(
        limb_model: MayaLimbModel) -> Optional[Union[Type[MayaRootLimb], Type[MayaEyeLimb]]]:
    build_type = get_build_type_from_limb_model(limb_model)
    limb_type = get_limb_type_from_build_type(build_type)
    return limb_type
