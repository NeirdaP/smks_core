from smks_core.logging import LOGGER
from smks_core.pymonk.maya.maya_limb_models.maya_limb_model import (
    MayaLimbModel)
from smks_core.pymonk.asset import Asset

from smks_core.pymonk.maya.maya_limbs.maya_limb_tools import create_maya_limb
from smks_core.pymonk.limbs.enums import BuildType
from smks_core.pymonk.maya.maya_limbs.maya_root_limb import MayaRootLimb
from smks_core.python.object_types import check_type


def create_maya_asset(name: str, naming_convention_name: str) -> Asset:
    LOGGER.info(f'name: {name}')
    # root_limb = get_maya_limb(build_type=BuildType.ROOT, asset_name=name,
    #                           naming_convention_name=naming_convention_name)
    root_limb = create_maya_limb(
            build_type=BuildType.ROOT, asset_name=name, parent=None,
            position=None, naming_convention_name=naming_convention_name)
    return Asset(root_limb)


def get_maya_asset_from_root_limb_model(
        root_limb_model: MayaLimbModel) -> Asset:
    LOGGER.info(f'Getting Asset from root_limb_model: {root_limb_model}...')
    check_type(root_limb_model, MayaLimbModel)
    root_limb = MayaRootLimb(root_limb_model)
    LOGGER.info(f'root_limb: {root_limb}')
    asset = Asset(root_limb)
    LOGGER.info(f'asset: {asset}')
    return asset
