import pytest

import maya.standalone

maya.standalone.initialize()


@pytest.fixture(scope='function')
def maya_scene():
    from smks_core.rigging.pymonk.assets.maya_asset import MayaAsset
    from smks_core.naming_conventions import DEFAULT_NAMING_CONVENTION_NAME

    import maya.cmds as cmds
    # Create a new Maya scene
    cmds.file(new=True, force=True)

    # Set up the scene with some objects --------------------------------------
    # -------------------------------------------------------------------------

    yield

    # Clean up the scene after the tests
    cmds.file(new=True, force=True)

@pytest.fixture(scope='function')
def asset():
    from smks_core.rigging.pymonk.assets.maya_asset import MayaAsset
    from smks_core.naming_conventions import DEFAULT_NAMING_CONVENTION_NAME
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
    from smks_core.rigging.pymonk.limbs.maya_limbs.maya_limb import MayaLimb
    root_limb = MayaLimb(root_limb_model)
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
    from smks_core.rigging.pymonk.limbs.settings.body_limbs import Spine
    return Spine()