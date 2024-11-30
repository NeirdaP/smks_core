from smks_core.pymonk.maya.maya_limb_model import (
    MayaLimbModel)
from smks_core.pymonk.assets.asset import Asset
from smks_core.python.object_types import check_type


def create_maya_asset(name: str, naming_convention_name: str) -> Asset:
    return Asset(name=name, model=None,
                 naming_convention_name=naming_convention_name)


def get_maya_asset_from_root_limb_model(
        root_limb_model: MayaLimbModel) -> Asset:
    check_type(root_limb_model, MayaLimbModel)
    return Asset(root_limb_model)
