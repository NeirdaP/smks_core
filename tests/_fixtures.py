import pytest

from smks_core.src.pymonk.core.limbs.settings.body_limbs import Spine
from smks_core.src.pymonk.core.limbs.settings.limb_settings import LimbSettings

from smks_core.src.pymonk.core.assets.asset import Asset
from smks_core.src.pymonk.core.maya.limb_type_tools import (
    get_maya_limb_from_model)
from smks_core.src.pymonk.core.maya.maya_assets.maya_asset_tools import (
    create_maya_asset)
from smks_core.src.pymonk.core.maya.maya_limb_models.maya_limb_model import (
    MayaLimbModel)
from smks_core.src.pymonk.core.maya.maya_limbs.maya_root_limb import (
    MayaRootLimb)


@pytest.fixture(scope='function')
def asset() -> Asset:
    from smks_core.src.maya.naming_conventions.constants import (
        DEFAULT_NAMING_CONVENTION_NAME)
    return create_maya_asset(
            name='TestAsset',
            naming_convention_name=DEFAULT_NAMING_CONVENTION_NAME)


@pytest.fixture(scope='function')
def root_limb_model(asset):
    return asset.root.model


@pytest.fixture(scope='function')
def root_limb(root_limb_model: MayaLimbModel) -> MayaRootLimb:
    """
    Initialize and root_limb from root_pymel_limb.
    Args:
        root_limb_model:

    Returns:
        Limb instance.

    """
    # root_limb = MayaLimb(root_limb_model)
    root_limb = get_maya_limb_from_model(root_limb_model)
    return root_limb


@pytest.fixture(scope='function')
def spine_limb_settings(root_limb_model) -> LimbSettings:
    """
    Initialize and root_limb from root_pymel_limb.
    Args:
        root_limb_model: MayaLimbModel

    Returns:
        limb instance.
    """
    return Spine()
