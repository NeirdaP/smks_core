from smks_core.pymonk.assets.maya.limbs.models.maya_limb_model import (
    MayaLimbModel)
from smks_core.pymonk.assets.maya.maya_asset import MayaAsset


def create_maya_asset(name: str, naming_convention_name: str) -> MayaAsset:
    MayaAsset(model=None, name=name,
              naming_convention_name=naming_convention_name)


def get_maya_asset_from_root_limb_model(
        root_limb_model: MayaLimbModel) -> MayaAsset:
    return MayaAsset(root_limb_model)
