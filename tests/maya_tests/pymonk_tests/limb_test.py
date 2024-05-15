# Import necessary modules
from ._fixtures import asset
from smks_core.tests.maya_tests._maya_fixtures import maya_scene


def test_limb_model_type(maya_scene, asset):
    from smks_core.pymonk.limbs.maya_limbs.model.maya_limb_model import (
        MayaLimbModel)
    cog_limb = asset.add_child_limb(asset, limb_type='cog')
    model = cog_limb.model
    assert isinstance(model, MayaLimbModel), f'Expected a root_limb with a ' \
                                             f'model of type MayaLimbModel, ' \
                                             f'got: {model} of type ' \
                                             f'{type(model)}.'
