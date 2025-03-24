from smks_core.src.pymonk.core.maya.limb_tools import create_maya_limb
from smks_core.src.pymonk.core.maya.maya_limb_models.maya_limb_model import (
    MayaLimbModel)
from smks_core.src.pymonk.core.assets.asset import Asset

from smks_core.src.pymonk.core.limbs.enums import BuildType
from smks_core.src.pymonk.core.maya.maya_limbs.maya_root_limb import MayaRootLimb
from smks_core.src.python.object_types import check_type


def create_maya_asset(name: str, naming_convention_name: str) -> Asset:
    root_limb = create_maya_limb(
            build_type=BuildType.ROOT, asset_name=name, parent=None,
            position=None, naming_convention_name=naming_convention_name)
    return Asset(root_limb)


def get_maya_asset_from_root_limb_model(
        root_limb_model: MayaLimbModel) -> Asset:
    check_type(root_limb_model, MayaLimbModel)
    root_limb = MayaRootLimb(root_limb_model)
    asset = Asset(root_limb)
    return asset
