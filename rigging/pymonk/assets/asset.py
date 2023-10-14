from smks_core.naming_conventions import DEFAULT_NAMING_CONVENTION_NAME

from smks_core.rigging.pymonk.limbs.maya_limbs.maya_limb import MayaLimb
from smks_core.rigging.pymonk.settings.pymonk_enum import PymonkEnum


class Asset(MayaLimb):
    _name = None

    def __init__(self, model=None, name=None):
        super().__init__(model=model, parent=None)
        self._LIMB_TYPE = None
        if not self.model and name:
            self.name = name

    def _init_from_model(self):
        super()._init_from_model()
        assert self.type == PymonkEnum.ROOT

    @property
    def name(self):
        return self._name

    @name.setter
    def name(self, new_name):
        assert isinstance(new_name, str), (f'Expected a new_name of type str, '
                                           f'got: {new_name} of type: '
                                           f'{type(new_name)}.')
        self._name = new_name

    def _get_limb_model(
            self, core_name, global_index=None, limb_settings=None,
            asset_name=None,
            naming_convention_name=DEFAULT_NAMING_CONVENTION_NAME,
            force_create=False):
        """
        Return a PymelLimb from a given name, whether it exists or not. If it
        exists, return an instance of the LimbLoc PymelNode, and if not, create
        one and return it.
        :param core_name: Core Name of the desired LimbLoc
        :type core_name: str
        :param global_index: Global Index of limb_models
        :type global_index: int
        :param limb_settings: Limb settings instance
        :type limb_settings: AbstractLimb
        :param asset_name: Asset Name of the desired PymelLimb (strictly for
        root limbs)
        :type asset_name: str
        :param naming_convention_name: Name of the desired Naming Convention
        :type naming_convention_name: str
        :param force_create: Set to True if you want to force the creation of a
        new PymelLimb
        :type force_create: bool
        :return: new or already existing LimbLoc Pymel instance
        :rtype: PymelLimb
        """
        raise NotImplementedError('Please implement this method.')

    def build_all_guides(self):
        """Build all asset guides."""
        self.root.build_guides(recursive=True)

    def delete_all_guides(self):
        """Delete all asset guides."""
        self.root.delete_guides(recursive=True)
