from smks_core.pymonk.assets.limb import Limb
from smks_core.pymonk.assets.maya.limbs.models.maya_limb_model import (
    MayaLimbModel)
from smks_core.maya.pymel.virtual_instances.get import get_virtual_instance_from_name


class MayaLimb(Limb):
    """
    Class that controls a Maya PymelLimb (considered a models)
    """
    _LIMB_MODEL_TYPE = MayaLimbModel

    @classmethod
    def get_new_or_existing_pymel_limb(cls, pymel_limb_name):
        return get_virtual_instance_from_name(pymel_limb_name,
                                              cls._LIMB_MODEL_TYPE)

    def __init__(self):
        super().__init__()
