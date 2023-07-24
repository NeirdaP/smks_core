from smks_core.naming_conventions import DEFAULT_NAMING_CONVENTION_NAME

from smks_core.rigging.pymonk.limbs.maya_limbs.maya_limb import MayaLimb
from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.\
    pymel_limb_exceptions import ExistingRootError
from smks_core.rigging.pymonk.limbs.settings import LimbSettingsManager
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
        assert self.type == PymonkEnum.ROOT

    @property
    def name(self):
        return self._name

    @name.setter
    def name(self, new_name):
        self._name = new_name

    @classmethod
    def _get_limb_type_next_increment(cls, limb_type, side=None):
        """
        Return the increment to create a new LimbModel of given limb_type to
        avoid name clashes.
        :param limb_type: Pymonk limbs type
        :type limb_type: str
        :param side: Pymonk side name
        :type side: str
        :return: increment value
        :rtype: int
        """
        limb_models_of_type = cls.get_limb_models_of_type(limb_type, side=side,
                                                          increment=None)
        if limb_models_of_type:
            return len(limb_models_of_type) + 1
        return 0

    def _make_sure_root_is_unique(self, is_root):
        """
        Check of required limb_models is of type root and if no other root
        exists.
        :param is_root: True if trying to create a new root, or False otherwise.
        :type is_root: bool
        :raises:
            ExistingRootError: if a root PymelLimb already exist in the scene.
        """
        if is_root and self.root.model:
            raise ExistingRootError('Only one single Asset Root can exist '
                                    'in a scene.')

    @staticmethod
    def get_new_or_existing_limb_model(limb_model_name):
        raise NotImplementedError('Please implement this method.')

    @classmethod
    def rename_existing_limb_models_of_same_type(cls, limb_type, side,
                                                 adding=False):
        """
        Rename previously existing limb_models of the same type and side to
        avoid, based on their global_index to avoid situations like:
        left_arm_limbs =
            - [l_arm_limb, l_arm2_limb, l_arm3_limb, etc...]
            or
            - left_arm_limbs = [l_arm1_limb, l_arm4_limb, l_arm_5_limb, etc...]
        :param limb_type: limbs type name
        :type limb_type: str
        :param side: side name
        :type side: str
        :param adding: True to force increment even when only one of his type
        exists. Necessary when adding a second limb_models of particular type
        for the first time.
        :type adding: bool
        :return: a dict of renamed pymel limbs
        :rtype: dict
        """
        raise NotImplementedError('Please implement this method.')

    @staticmethod
    def get_limb_models():
        """
        List all existing instances of PymelLimb in the scene.
        :return: All instances of PymelLimb in the scene.
        :rtype: list
        """
        raise NotImplementedError('Please implement this method.')

    @classmethod
    def get_limb_models_of_type(cls, limb_type, side=None, increment=None):
        """
        Return a list of PymelLimb instances with the given limb_type
        :param limb_type: limb_type
        :type limb_type: str, unicode
        :param side: limbs side name
        :type side: str, unicode
        :param increment: limbs increment (when more than one of the same type)
        :type increment: int, None
        :return: list of PymelLimb instances
        :rtype: list
        """
        raise NotImplementedError('Please implement this method.')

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

    def get_initialized_limb_model(
            self, limb_type, limb_settings=None, limb_model=None,
            asset_name=None,
            naming_convention_name=DEFAULT_NAMING_CONVENTION_NAME):
        """
        Get a limbs instance of the required limb_type
        :param limb_type: required limbs type
        :type limb_type: str
        :param limb_settings: required limbs settings
        :type limb_settings: LimbSettingsManager
        :param limb_model: limb_models instance (optional)
        :type limb_model: PymelLimb
        :param asset_name: asset_name, for Root limbs only (optional)
        :type asset_name: str
        :param naming_convention_name: NamingConvention name
        :type naming_convention_name: str
        :raise TypeError: if limb_type argument is not a string
        :return: Limb instance
        :rtype: Limb
        """
        raise NotImplementedError('Please implement this method.')
