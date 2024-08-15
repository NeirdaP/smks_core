import pytest


@pytest.fixture(scope='function')
def asset():
    from smks_core.pymonk.assets.maya.maya_asset import MayaAsset
    from smks_core.maya.naming_conventions.constants import \
        DEFAULT_NAMING_CONVENTION_NAME
    return MayaAsset(model=None, name='TestAsset',
                     naming_convention_name=DEFAULT_NAMING_CONVENTION_NAME)


@pytest.fixture(scope='function')
def root_limb_model(asset):
    return asset.model


@pytest.fixture(scope='function')
def root_limb(root_limb_model):
    """
    Initialize and root_limb from root_pymel_limb.
    :param root_limb_model:
    :type root_limb_model: MayaLimbModel
    :return: limb instance.
    :rtype: Limb
    """
    from smks_core.pymonk.assets.maya.limbs.extended_maya_limb import (
    ExtendedMayaLimb)
    root_limb = ExtendedMayaLimb(root_limb_model)
    return root_limb


@pytest.fixture(scope='function')
def spine_limb_settings(root_limb_model):
    """
    Initialize and root_limb from root_pymel_limb.
    :param root_limb_model:
    :type root_limb_model: MayaLimbModel
    :return: limb instance.
    :rtype: Limb
    """
    from smks_core.pymonk.assets.maya.limbs.settings.body_limbs import Spine
    return Spine()
