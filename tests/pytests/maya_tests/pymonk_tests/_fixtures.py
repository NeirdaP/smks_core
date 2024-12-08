import pytest

from smks_core.pymonk.maya.maya_limb_models.maya_limb_model import (
    MayaLimbModel)
from smks_core.pymonk.asset import Asset
from smks_core.pymonk.maya.maya_limbs._extended_maya_limb import (
    ExtendedMayaLimb)


@pytest.fixture(scope='function')
def asset() -> Asset:
    from smks_core.maya.naming_conventions.constants import (
        DEFAULT_NAMING_CONVENTION_NAME)
    return Asset(model=None, name='TestAsset',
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
    from smks_core.pymonk.maya.maya_limbs._extended_maya_limb import (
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
    from smks_core.pymonk.limbs.settings.body_limbs import Spine
    return Spine()
