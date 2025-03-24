from typing import Union

from smks_core.src.pymonk.core.maya.maya_limb_models.maya_limb_model import (
    MayaLimbModel)
from smks_core.src.pymonk.core.maya.maya_limb_models.attributes import (
    get_build_type_from_limb_model)
from smks_core.src.pymonk.core.maya.maya_limbs.maya_eye_limb import MayaEyeLimb

from smks_core.src.pymonk.core.maya.maya_limbs.maya_limb import MayaLimb
from smks_core.src.pymonk.core.maya.maya_limbs.maya_limb_type_registry import \
    get_limb_type_from_build_type
from smks_core.src.pymonk.core.maya.maya_limbs.maya_root_limb import MayaRootLimb


def get_maya_limb_from_model(
        limb_model: MayaLimbModel) -> Union[MayaRootLimb, MayaEyeLimb, MayaLimb]:
    build_type = get_build_type_from_limb_model(limb_model)
    limb_type = get_limb_type_from_build_type(build_type)
    if limb_type is None:
        limb_type = MayaLimb

    limb = limb_type(limb_model)
    return limb
