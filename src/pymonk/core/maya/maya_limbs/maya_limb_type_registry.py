from typing import Union

from smks_core.src.pymonk.core.maya.maya_limbs.maya_eye_limb import MayaEyeLimb
from smks_core.src.pymonk.core.limbs.enums import BuildType
from smks_core.src.pymonk.core.maya.maya_limbs.maya_root_limb import (
    MayaRootLimb)


def get_limb_type_from_build_type(build_type: Union[BuildType, str]):
    if build_type is BuildType.ROOT or build_type == BuildType.ROOT.value:
        return MayaRootLimb
    elif build_type is BuildType.EYE or build_type == BuildType.EYE.value:
        return MayaEyeLimb
    else:
        return None
