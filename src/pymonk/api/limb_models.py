from smks_core.src.pymonk.core.enums.pymonk_enum import PymonkEnum
from smks_core.src.pymonk.core.maya.maya_limb_models.utils import (
    get_limb_models_of_build_type)


def get_root_limb_models(ignore_referenced=True):
    return get_limb_models_of_build_type(PymonkEnum.ROOT, side=None,
                                         ignore_referenced=ignore_referenced)
