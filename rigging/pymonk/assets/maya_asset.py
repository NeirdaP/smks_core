from smks_core.logging import LOGGER, Indent
from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.pymel_limb_exceptions import \
    MissingPymelLimbAttributeError

from smks_core.utils.maya import pymel_tools

from smks_core.naming_conventions import DEFAULT_NAMING_CONVENTION_NAME, \
    get_convention

from smks_core.rigging.pymonk.assets.asset import Asset
from smks_core.rigging.pymonk.limbs.limb_models.maya_limb_model \
    import MayaLimbModel
from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.\
    pymel_limb_attributes import AttributesEnum
from smks_core.rigging.pymonk.limbs.settings import LimbSettingsManager
from smks_core.rigging.pymonk.limbs.settings.limb_settings import LimbSettings
from smks_core.rigging.pymonk.settings.pymonk_enum import PymonkEnum


class MayaAsset(Asset):
    def __init__(self, model=None, asset_name=None):
        assert model or asset_name, f'Expected either an existing model, or ' \
                                    f'an asset_name, got: {model}, {asset_name}'
        if asset_name:
            assert isinstance(asset_name, str), \
                f'Expected asset_name of type str, got: {asset_name} of type: '\
                f'{type(asset_name)}.'

        super(MayaAsset, self).__init__(model=model)
        assert isinstance(self.model, MayaLimbModel)

    @property
    def name(self):
        LOGGER.info('Returning asset_name...')
        asset_name = self.model.asset_name.get()
        LOGGER.info(f'asset_name: {asset_name}')
        return asset_name

    @name.setter
    def name(self, new_name):
        self.model.asset_name.set(new_name)

    @property
    def background_path(self):
        try:
            return self.get_attribute_value(AttributesEnum.BACKGROUND_PATH)
        except MissingPymelLimbAttributeError:
            return None

    @background_path.setter
    def background_path(self, path):
        bg_attr_model = AttributesEnum.BACKGROUND_PATH
        try:
            attr = self.get_attribute(bg_attr_model)
            LOGGER.info(f'attr1: {attr}')
        except MissingPymelLimbAttributeError:
            attr = self.add_limb_attribute(bg_attr_model)
            LOGGER.info(f'attr2: {attr}')
            attr = self.get_attribute(bg_attr_model)
            LOGGER.info(f'attr3: {attr}')
        attr.set(path)

    @property
    def background_pos(self):
        try:
            return self.get_attribute_value(AttributesEnum.BACKGROUND_POS)
        except MissingPymelLimbAttributeError:
            return None

    @background_pos.setter
    def background_pos(self, path):
        bg_attr_model = AttributesEnum.BACKGROUND_POS
        try:
            attr = self.get_attribute(bg_attr_model)
            LOGGER.info(f'attr1: {attr}')
        except MissingPymelLimbAttributeError:
            attr = self.add_limb_attribute(bg_attr_model)
            LOGGER.info(f'attr2: {attr}')
        attr.set(path)

    @property
    def background_scale(self):
        try:
            return self.get_attribute_value(AttributesEnum.BACKGROUND_SCALE)
        except MissingPymelLimbAttributeError:
            return None

    @background_scale.setter
    def background_scale(self, pos):
        bg_attr_model = AttributesEnum.BACKGROUND_SCALE
        try:
            attr = self.get_attribute(bg_attr_model)
            LOGGER.info(f'attr1: {attr}')
        except MissingPymelLimbAttributeError:
            attr = self.add_limb_attribute(bg_attr_model)
            LOGGER.info(f'attr2: {attr}')
        attr.set(pos)

    @staticmethod
    def _get_ordered_sides(side) -> list:
        """
        Return a list of all sides, with given side as first side always.
        :param side: side name to put first in the list.
        :type side: str
        :return: list of sides with given side as first index.
        :rtype: list
        """
        ordered_sides = PymonkEnum.EXTENDED_SIDES
        ordered_sides.pop(ordered_sides.index(side))
        ordered_sides.insert(0, side)
        return ordered_sides

    @staticmethod
    def sort_limb_models_with_global_index(limb_models):
        """
        Return a sorted list of given limb_models based on their ascending
        global_index
        :param limb_models: list of PymelLimbs to sort
        :type limb_models: list
        :return: sorted list of PymelLimbs based on their ascending global index
        :rtype: list
        """
        return sorted(limb_models, key=lambda x: x.global_index.get())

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
        ind = Indent(0)
        LOGGER.debug(f'Renaming existing limb_models of type {limb_type} ('
                     f'optional side: {side})...')
        renamed_limb_models = []
        for ordered_side in cls._get_ordered_sides(side):
            LOGGER.debug(f'{ind.nt(1)}Renaming side: {ordered_side}...')
            limb_models_of_type = cls.get_limb_models_of_type(limb_type,
                                                              side=ordered_side)
            if limb_models_of_type:
                ordered_limb_models_of_type = \
                    cls.sort_limb_models_with_global_index(limb_models_of_type)

                for i, limb_model in enumerate(ordered_limb_models_of_type):
                    old_limb_model_name = limb_model.name()
                    if len(ordered_limb_models_of_type) > 1 or adding:
                        increment = i + 1
                    else:
                        increment = 0
                    limb_model.set_locked_attribute(AttributesEnum.INCREMENT,
                                                    increment)
                    renamed = limb_model.set_name()
                    if renamed:
                        old_new_names = (old_limb_model_name, limb_model.name())
                        LOGGER.debug(f'{ind.nt(2)}old_new_names: '
                                     f'{old_new_names}')
                        renamed_limb_models.append(old_new_names)

        LOGGER.debug(f'Renamed {len(renamed_limb_models)} limb_models.')
        return renamed_limb_models

    @staticmethod
    def get_limb_models():
        """
        List all existing instances of PymelLimb in the scene.
        :return: All instances of PymelLimb in the scene.
        :rtype: list
        """
        return pymel_tools.list_virtual_instances(MayaLimbModel)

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
        LOGGER.info('limb_type: {}'.format(limb_type))
        LOGGER.info('side: {}'.format(side))
        LOGGER.info('increment: {}'.format(increment))
        limb_models_of_type = set()
        for limb_model in cls.get_limb_models():
            LOGGER.info(f'limb_model: {limb_model}')
            limb_model_type = limb_model.otherType.get()
            if limb_model_type == limb_type:
                if side is None and increment is None:
                    # pymel limbs matches specified type
                    limb_models_of_type.add(limb_model)
                else:
                    pymel_side_name = limb_model.get_side_name()
                    pymel_increment = limb_model.increment.get()
                    if all([side,
                            increment,
                            pymel_side_name == side,
                            pymel_increment == increment]):
                        limb_models_of_type.add(limb_model)
                    elif all([side,
                              not increment,
                              pymel_side_name == side]):
                        # pymel limbs matches specified type and side
                        limb_models_of_type.add(limb_model)
                    elif all([not side,
                              increment,
                              pymel_increment == increment]):
                        # pymel limbs matches specified type and increment
                        limb_models_of_type.add(limb_model)

        return list(limb_models_of_type)

    @staticmethod
    def get_new_or_existing_limb_model(limb_model_name):
        LOGGER.debug(f'Getting new or existing limb_models from name'
                     f' {limb_model_name}...')
        return pymel_tools.get_virtual_instance_from_name(
            limb_model_name, MayaLimbModel)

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
        LOGGER.debug(f'core_name: {core_name}')
        LOGGER.debug(f'global_index: {global_index}')
        LOGGER.debug(f'settings: {limb_settings}')
        is_limb_settings = isinstance(limb_settings, LimbSettings)
        LOGGER.debug(f'isinstance(settings, BaseLimb): {is_limb_settings}')
        if not isinstance(limb_settings, LimbSettings):
            raise TypeError(f'Expected settings inheriting from '
                            f'{LimbSettings}, got: {type(limb_settings)} '
                            f'inheriting from {super(limb_settings)}.')
        naming_convention = get_convention(naming_convention_name)
        limb_type = core_name
        side = limb_settings.side
        # self._check_new_global_index(global_index)
        self.rename_existing_limb_models_of_same_type(limb_type, side,
                                                      adding=True)
        # override settings increment with next available increment for
        # this limb_type and side
        limb_settings.increment = self._get_limb_type_next_increment(
            limb_type=limb_type, side=side)

        is_root = limb_type == PymonkEnum.ROOT
        self._make_sure_root_is_unique(is_root)

        if force_create:
            limb_model = None
        else:
            # Build limb_models name
            limb_model_name = naming_convention.get_name(
                core_name, 'limb', side=side, extra_part='')
            limb_model = self.get_new_or_existing_limb_model(limb_model_name)
            limb_settings.initialize(limb_model,
                                     asset_name if is_root else global_index)
            self.rename_existing_limb_models_of_same_type(limb_type, side)
        return limb_model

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
        if limb_model is None:
            global_index = self._get_next_global_index()
            if limb_settings is None:
                limb_settings = LimbSettingsManager.get_from_name(limb_type)
            LOGGER.debug(f'settings: {limb_settings}')
            # Get a new limb_models
            limb_model = self._get_limb_model(
                global_index=global_index,
                core_name=limb_type,
                limb_settings=limb_settings,
                asset_name=asset_name,
                naming_convention_name=naming_convention_name)
        else:
            raise ValueError('Returning None')
        return limb_model
