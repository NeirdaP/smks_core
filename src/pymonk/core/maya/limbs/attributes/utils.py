from typing import List

from smks_core.src.pymonk.core.maya.limbs.attributes.limb_attributes import (
    LimbAttribute)
from smks_core.src.pymonk.core.maya.maya_limbs.maya_limb import MayaLimb


def get_common_limb_settings(limbs):
    limbs_dicts = [_.get_user_settings_attributes_dict() for _ in limbs]

    common_settings_dict = {}
    for i, limb_dict in enumerate(limbs_dicts):
        for key, value in limb_dict.items():
            common_settings_dict[key] = set()  # add keys to dict

    for i, limb_dict in enumerate(limbs_dicts):
        for key, value in limb_dict.items():
            common_settings_dict[key].add(value)  # add value
    return common_settings_dict


def set_limbs_build_type(limbs: List[MayaLimb], build_type: str):
    for limb in limbs:
        limb.attribute.set(LimbAttribute.BUILD_TYPE, build_type)
