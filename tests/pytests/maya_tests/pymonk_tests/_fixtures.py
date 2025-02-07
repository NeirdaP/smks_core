import pytest

from smks_core.pymonk.assets.maya.limbs.models.maya_limb_model import (
    MayaLimbModel)
from smks_core.pymonk.assets.maya.maya_asset import MayaAsset
from smks_core.pymonk.assets.maya.limbs.extended_maya_limb import (
    ExtendedMayaLimb)


@pytest.fixture(scope='function')
def asset() -> MayaAsset:
    from smks_core.maya.naming_conventions.constants import (
        DEFAULT_NAMING_CONVENTION_NAME)
    return MayaAsset(model=None, name='TestAsset',
                     naming_convention_name=DEFAULT_NAMING_CONVENTION_NAME)


@pytest.fixture(scope='function')
def root_limb_model(asset):
    return asset.model


@pytest.fixture(scope='function')
def root_limb(root_limb_model: MayaLimbModel) -> ExtendedMayaLimb:
    """
    Initialize and root_limb from root_pymel_limb.
    Args:
        root_limb_model:

    Returns:
        Limb instance.

    """
    from smks_core.pymonk.assets.maya.limbs.extended_maya_limb import (
    ExtendedMayaLimb)
    root_limb = ExtendedMayaLimb(root_limb_model)
    return root_limb


@pytest.fixture(scope='function')
def spine_limb_settings(root_limb_model) -> ExtendedMayaLimb:
    """
    Initialize and root_limb from root_pymel_limb.
    Args:
        root_limb_model: MayaLimbModel

    Returns:
        limb instance.
    """
    from smks_core.pymonk.assets.maya.limbs.settings.body_limbs import Spine
    return Spine()
