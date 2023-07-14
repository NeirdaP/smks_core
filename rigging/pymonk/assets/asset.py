from smks_core.rigging.pymonk.limbs.maya_limbs.maya_limb import MayaLimb
from smks_core.rigging.pymonk.settings.pymonk_enum import PymonkEnum


class Asset(MayaLimb):
    _name = None

    def __init__(self, model=None, asset_name=None):
        assert model or asset_name, f'Expected either an existing model, or ' \
                                    f'an asset_name, got: {model}, {asset_name}'
        if asset_name:
            assert isinstance(asset_name, str), \
                f'Expected asset_name of type str, got: {asset_name} of type: '\
                f'{type(asset_name)}.'

        super(Asset, self).__init__(model=model)
        assert isinstance(self.model, MayaLimb)
        assert self.type == PymonkEnum.ROOT

    @property
    def name(self):
        return self._name

    @name.setter
    def name(self, new_name):
        self._name = new_name
