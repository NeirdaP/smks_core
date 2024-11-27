from smks_core.pymonk.assets.maya.limbs.models.maya_limb_model import (
    MayaLimbModel)
from smks_core.pymonk.assets.maya.maya_asset import MayaAsset
from smks_core.python.object_types import check_type


def create_maya_asset(name: str, naming_convention_name: str) -> MayaAsset:
    return MayaAsset(name=name, model=None,
                     naming_convention_name=naming_convention_name)


def get_maya_asset_from_root_limb_model(
        root_limb_model: MayaLimbModel) -> MayaAsset:
    check_type(root_limb_model, MayaLimbModel)
    return MayaAsset(root_limb_model)
