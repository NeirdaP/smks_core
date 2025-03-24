from smks_core.src.pymonk.core.maya.maya_limb_models.maya_limb_model import (
    MayaLimbModel)


def root_model_is_valid(limb_model: MayaLimbModel):
    assert f'{limb_model}' == 'root_limb', (
        f'Expected limb.root equal to: \'root_limb\', got: {limb_model.root}.')
