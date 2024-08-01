from smks_core.pymonk.enums.pymonk_enum import PymonkEnum
from smks_core.pymonk.limbs.maya_limbs.maya_limb_model_manager import (
    MayaLimbModelManager)


def get_root_limb_models(ignore_referenced=True):
    return MayaLimbModelManager.get_limb_models_of_type(
                        PymonkEnum.ROOT, side=None,
                        ignore_referenced=ignore_referenced)
