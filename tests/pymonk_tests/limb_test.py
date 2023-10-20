# Import necessary modules
from ._fixtures import maya_scene, asset, root_limb_model, root_limb


def test_limb_model_type(maya_scene, asset):
    from smks_core.rigging.pymonk.limbs.limb_models.maya_limb_model \
        import MayaLimbModel
    limb_settings = asset.get_limb_settings('cog')
    cog_limb = asset.add_child_limb(limb_settings, asset)
    model = cog_limb.model
    assert isinstance(model, MayaLimbModel), f'Expected a root_limb with a ' \
                                             f'model of type MayaLimbModel, ' \
                                             f'got: {model} of type ' \
                                             f'{type(model)}.'
