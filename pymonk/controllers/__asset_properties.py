from smks_core.logging import LOGGER, Indent
from smks_core.maya.naming_conventions.tools import get_convention
from smks_core.maya.naming_conventions.constants import \
    DEFAULT_NAMING_CONVENTION_NAME
from smks_core.pymonk.assets.maya.limbs.model.attributes import AttributesEnum
from smks_core.pymonk.assets.maya.limbs.model.pymel_limb_controller import (
    PymelLimbController)
from smks_core.pymonk.assets.maya.limbs.settings import LimbSettingsManager
from smks_core.pymonk.assets.maya.limbs.settings.limb_settings import LimbSettings

from smks_core.pymonk.exceptions import MultipleRootsError, ExistingRootError
from smks_core.pymonk.enums.pymonk_enum import PymonkEnum


class AssetProperties(PymelLimbController):
    """
    TODO - DEPRECATED
    """
    def __init__(self):
        super().__init__()

    @property
    def root_limb_model(self):
        """
        List all existing PymelLimb instances of type PymonkEnum.ROOT
        in the Maya scene and return the first one.
        :return: PymelLimb instance if a root_limb exists or None
        :rtype: PymelLimb, None
        """
        root_pymel_limbs = self.get_pymel_limbs_of_type(PymonkEnum.ROOT)
        if not root_pymel_limbs:
            return None
        if len(root_pymel_limbs) > 1:
            raise MultipleRootsError(
                'Expected only one PymelLimb of type \'{}\', found: {}.'
                .format(PymonkEnum.ROOT, len(root_pymel_limbs)))
        return root_pymel_limbs[0]

    @property
    def asset_name(self):
        """
        Return asset_name of the root LimbLoc in the scene if any.
        :return: asset_name or None if no root in the scene
        :rtype: str, unicode, None
        """
        root_pymel_limb = self.root_limb_model
        if root_pymel_limb is None:
            return None
        asset_name = root_pymel_limb.asset_name.get()
        return asset_name

    @asset_name.setter
    def asset_name(self, asset_name):
        self.root_limb_model.asset_name.set(asset_name)

    @classmethod
    def _get_limb_type_next_increment(cls, limb_type, side=None):
        """
        Return the increment to create a new PymeLimb of given limb_type to
        avoid name clashes.
        :param limb_type: Pymonk limbs type
        :type limb_type: str
        :param side: Pymonk side name
        :type side: str
        :return: increment value
        :rtype: int
        """
        LOGGER.warning('DEPRECATED, use Asset._get_limb_type_next_increment() '
                       'instead.')
        pymel_limbs_of_type = cls.get_pymel_limbs_of_type(limb_type, side=side,
                                                          increment=None)
        if pymel_limbs_of_type:
            return len(pymel_limbs_of_type) + 1
        return 0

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

    @classmethod
    def rename_existing_pymel_limbs_of_same_type(cls, limb_type, side,
                                                 adding=False):
        """
        Rename previously existing pymel_limbs of the same type and side to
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
        exists. Necessary when adding a second pymel_limbs of particular type
        for the first time.
        :type adding: bool
        :return: a dict of renamed pymel limbs
        :rtype: dict
        """
        LOGGER.warning('DEPRECATED, '
                       'use Asset.rename_existing_limb_models_of_same_type() '
                       'instead.')
        ind = Indent(0)
        LOGGER.debug(f'Renaming existing pymel_limbs of type {limb_type} ('
                     f'optional side: {side})...')
        renamed_pymel_limbs = []
        for ordered_side in cls._get_ordered_sides(side):
            LOGGER.debug(f'{ind.nt(1)}Renaming side: {ordered_side}...')
            pymel_limbs_of_type = cls.get_pymel_limbs_of_type(limb_type,
                                                              side=ordered_side)
            if pymel_limbs_of_type:
                ordered_pymel_limbs_of_type = \
                    cls.sort_pymel_limbs_with_global_index(pymel_limbs_of_type)

                for i, pymel_limb in enumerate(ordered_pymel_limbs_of_type):
                    old_pymel_limb_name = pymel_limb.name()
                    if len(ordered_pymel_limbs_of_type) > 1 or adding:
                        increment = i + 1
                    else:
                        increment = 0
                    raise DeprecationWarning('Deprecated Error')
                    # pymel_limb.set_locked_attribute(AttributesEnum.INCREMENT,
                    #                                 increment)
                    renamed = pymel_limb.set_name()
                    if renamed:
                        old_new_names = (old_pymel_limb_name, pymel_limb.name())
                        LOGGER.debug(f'{ind.nt(2)}old_new_names: '
                                     f'{old_new_names}')
                        renamed_pymel_limbs.append(old_new_names)

        LOGGER.debug(f'Renamed {len(renamed_pymel_limbs)} pymel_limbs.')
        return renamed_pymel_limbs

    def _make_sure_root_is_unique(self, is_root):
        """
        Check of required pymel_limbs is of type root and if no other root
        exists.
        :param is_root: True if trying to create a new root, or False otherwise.
        :type is_root: bool
        :raises:
            ExistingRootError: if a root PymelLimb already exist in the scene.
        """
        if is_root and self.root_limb_model:
            raise ExistingRootError('Only one single Asset Root can exist '
                                    'in a scene.')

    def _check_new_global_index(self, global_index):
        if global_index <= self._get_max_global_index():
            raise IndexError(f'Expected a global index superior to all previous'
                             f'ones, got {global_index}.')

    def _get_pymel_limb(
            self, core_name, global_index=None, limb_settings=None,
            asset_name=asset_name,
            naming_convention_name=DEFAULT_NAMING_CONVENTION_NAME,
            force_create=False):
        """
        Return a PymelLimb from a given name, whether it exists or not. If it
        exists, return an instance of the LimbLoc PymelNode, and if not, create
        one and return it.
        :param core_name: Core Name of the desired LimbLoc
        :type core_name: str
        :param global_index: Global Index of pymel_limbs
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
        is_limb_settings = isinstance(limb_settings, LimbSettings)
        if not isinstance(limb_settings, LimbSettings):
            raise TypeError(f'Expected settings inheriting from '
                            f'{LimbSettings}, got: {type(limb_settings)} '
                            f'inheriting from {super(limb_settings)}.')
        naming_convention = get_convention(naming_convention_name)
        limb_type = core_name
        side = limb_settings.side
        # self._check_new_global_index(global_index)
        self.rename_existing_pymel_limbs_of_same_type(limb_type, side,
                                                      adding=True)
        # override settings increment with next available increment for
        # this limb_type and side
        limb_settings.increment = self._get_limb_type_next_increment(
            limb_type=limb_type, side=side)

        is_root = limb_type == PymonkEnum.ROOT
        self._make_sure_root_is_unique(is_root)

        if force_create:
            pymel_limb = None
        else:
            # Build pymel_limbs name
            pymel_limb_name = naming_convention.get_name(core_name, 'limb',
                                                         side=side,
                                                         extra_part='')
            pymel_limb = self.get_new_or_existing_pymel_limb(pymel_limb_name)
            # limb_settings.initialize(pymel_limb)
            initializer = limb_settings.get_initializer()
            initializer(pymel_limb, limb_settings)
            self.rename_existing_pymel_limbs_of_same_type(limb_type, side)
        return pymel_limb

    @classmethod
    def _recursive_get_highest_index(cls, limb, indent=0):
        """
        Return the highest index among limbs and its children's global index
        value.
        :param limb: pymel limbs
        :type limb: PymelLimb
        :param indent: logging indentation value
        :type indent: int
        :return: highest global_index found in limbs and all of its children.
        :rtype: int
        """
        LOGGER.warning('DEPRECATED, please use '
                       'MayaLimb._recursive_get_highest_index() instead.')
        ind = Indent(indent)
        LOGGER.debug(f'{ind.nt()}Getting highest index from {limb}...')
        global_index = limb.global_index.get()
        LOGGER.debug(f'{ind.nt(1)}{limb}.global_index: {global_index}')
        indexes = [global_index, ]
        for child in limb.get_children():
            indexes.append(cls._recursive_get_highest_index(child,
                                                            indent=indent + 1))
        LOGGER.debug(f'{ind.nt(1)}indexes: {indexes}')
        return max(indexes)

    def _get_max_global_index(self):
        LOGGER.warning('DEPRECATED, please use '
                       'MayaAsset._get_max_global_index() instead.')
        root_limb = self.root_limb_model
        LOGGER.debug(f'root_limb: {root_limb}')
        if root_limb:
            max_global_index = self._recursive_get_highest_index(root_limb)
            LOGGER.debug(f'max_global_index: {max_global_index}')
            return max_global_index
        else:
            return 0

    def _get_next_global_index(self):
        LOGGER.warning('DEPRECATED, please use '
                       'MayaLimb._get_next_global_index() instead.')
        root = self.root_limb_model
        if root:
            children = root.get_children(ad=True)
            LOGGER.debug(f'children: {children}')
            min_global_index = len(children)
            max_global_index = self._get_max_global_index()
            LOGGER.debug(f'min_global_index: {min_global_index}')
            LOGGER.debug(f'max_global_index: {max_global_index}')
            if max_global_index < min_global_index:
                raise IndexError(
                    'Expected a minimum global index of {}, got {}'.format(
                        min_global_index, max_global_index))
            next_global_index = max_global_index + 1
            LOGGER.debug(f'next_global_index: {next_global_index}')
            return next_global_index
        else:
            return 0

    @staticmethod
    def get_limb_settings(limb_type):
        """
        :param limb_type: limb_type name string
        :type limb_type: str
        :return: BaseLimb instance, based on given limb_type name
        :rtype: AbstractLimb
        """
        LOGGER.warning('DEPRECATED - please use '
                       'MayaLimbModelManager.get_limb_settings() method '
                       'instead.')
        limb_settings = LimbSettingsManager.get_from_name(limb_type)
        LOGGER.debug(f'settings.side: {limb_settings.side}')
        if limb_settings is None:
            raise TypeError(f'Expected a valid limb_type string ('
                            f'{LimbSettingsManager.get_names()}), got '
                            f'{limb_type}.')
        return limb_settings
