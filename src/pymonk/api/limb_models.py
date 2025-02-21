from smks_core.src.pymonk.enums.pymonk_enum import PymonkEnum
from smks_core.src.pymonk.maya.maya_limb_models.maya_limb_model_tools import (
    get_limb_models_of_build_type)


def get_root_limb_models(ignore_referenced=True):
    return get_limb_models_of_build_type(PymonkEnum.ROOT, side=None,
                                         ignore_referenced=ignore_referenced)
