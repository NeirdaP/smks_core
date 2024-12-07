from smks_core.logging import LOGGER
from smks_core.pymonk.api.limb_models import get_root_limb_models
from smks_core.pymonk.maya.maya_limb_models.maya_limb_model import (
    MayaLimbModel)
from smks_core.pymonk.asset import Asset
from smks_core.pymonk.maya.maya_limb_models.maya_limb_model_tools import \
    get_limb_models
from smks_core.pymonk.maya.maya_limbs.maya_limb_tools import (get_maya_limb,
                                                              BuildType)
from smks_core.pymonk.maya.maya_limbs.maya_root_limb import MayaRootLimb
from smks_core.python.object_types import check_type


def create_maya_asset(name: str, naming_convention_name: str) -> Asset:
    # manager = MayaLimbModelManager()
    # root_limb_model = manager.get_limb_model_from_limb_settings(
    #         build_type='root', asset_name=name,
    #         naming_convention_name=naming_convention_name)
    # root_limb = MayaRootLimb(root_limb_model)
    root_limb = get_maya_limb(build_type=BuildType.ROOT, asset_name=name,
                              naming_convention_name=naming_convention_name)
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
