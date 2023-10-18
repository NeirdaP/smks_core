from collections import OrderedDict

from smks_core.logging import LOGGER

from smks_core.naming_conventions import DEFAULT_NAMING_CONVENTION_NAME

from smks_core.utils.python.dict_tools import count_key_occurrences

from smks_core.rigging.pymonk.limbs.maya_limbs.maya_limb import MayaLimb
from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs. \
    pymel_limb_exceptions import (MissingRootError, ExistingRootError, )
from smks_core.rigging.pymonk.settings.pymonk_enum import PymonkEnum
from smks_core.rigging.pymonk.assets.asset import Asset


class MayaAssetStructureManager(Asset):
    def __init__(self, model=None, name=None,
                 naming_convention_name=DEFAULT_NAMING_CONVENTION_NAME):
        super().__init__(model=model)
        self._LIMB_TYPE = MayaLimb
        if not model:
            self._create_root_model(
                asset_name=name, naming_convention_name=naming_convention_name)
            LOGGER.info(f'self.model: {self.model}')

    @classmethod
    def _recursive_get_highest_index(cls, limb, indent=0):
        """
        Return the highest index among limbs and its children's global index
        value.
        :param limb: pymel limbs
        :type limb: self._LIMB_MODEL_TYPE
        :param indent: logging indentation value
        :type indent: int
        :return: the highest global_index found in limbs and all of its
        children.
        :rtype: int
        """
        global_index = limb.global_index
        indexes = [global_index, ]
        for child in limb.children:
            indexes.append(cls._recursive_get_highest_index(child,
                                                            indent=indent + 1))
        return max(indexes)

    def _create_root_model(self, asset_name, naming_convention_name):
        """
        This method creates and initializes a root model limb for a given asset. It configures
        the limb based on the provided asset name and naming convention.

        Args:
            asset_name (str): The name of the asset to which the root model belongs.
            naming_convention_name (str): The naming convention for the limb.

        Returns:
            MayaLimbModel: The initialized root limb model.
        """
        root_limb_settings = self.get_limb_settings(PymonkEnum.ROOT,
                                              global_index=0)
        self.model = self.create_limb_model(
            root_limb_settings, asset_name=asset_name,
            naming_convention_name=naming_convention_name)
        # return self.get_initialized_pymel_limb(
        #     limb_type=root_type,
        #     limb_settings=root_limb_settings,
        #     asset_name=asset_name,
        #     naming_convention_name=naming_convention_name)

    def _get_max_global_index(self):
        max_global_index = self._recursive_get_highest_index(self)
        LOGGER.debug(f'max_global_index: {max_global_index}')
        return max_global_index

    def _get_next_global_index(self):
        root = self.root
        if root:
            children = root.model.get_children(ad=True)
            LOGGER.debug(f'children: {children}')
            min_global_index = len(children)
            max_global_index = self._get_max_global_index()
            LOGGER.debug(f'min_global_index: {min_global_index}')
            LOGGER.debug(f'max_global_index: {max_global_index}')
            if max_global_index < min_global_index:
                raise IndexError(f'Expected a minimum global index of '
                                 f'{min_global_index}, got {max_global_index}')
            next_global_index = max_global_index + 1
            LOGGER.debug(f'next_global_index: {next_global_index}')
            return next_global_index
        else:
            return 0

    def add_child_limb(self, child_limb_settings, parent_limb, position=None):
        """
        Store the next available global index value inside given
        limb_settings and add a new child limb to the given parent
        :param parent_limb: (self._LIMB_TYPE)
        :param child_limb_settings: (LimbSettings)
        :param position: optional position override
        :return: new child limb (self._LIMB_TYPE)
        """
        child_limb_settings.global_index = self._get_next_global_index()
        return self._LIMB_TYPE(limb_settings=child_limb_settings,
                               parent=parent_limb, position=position)

    def add_recursive_children_limbs(self, hierarchy_dict, limb):
        """
        Recursively add children based on given children_structure_dict of
        child_limb_types.
        :param hierarchy_dict: dict describing each children limb_type as a
        key, and a list of dict for grand children {'child_type': [{
        'grand_child_type': []}]}
        :type hierarchy_dict: dict
        :param limb:
        :raise TypeError: if given children_structure_dict is not a dict
        :raise TypeError: if child_limb_type key of children_structure_dict is
        not a string
        :raises
            TypeError: if grand_children_dicts_list value of
            children_structure_dict is not a list
        """
        if not isinstance(hierarchy_dict, (dict, OrderedDict)):
            raise TypeError(f'Expected {(dict, OrderedDict)}, got '
                            f'{type(hierarchy_dict)}.')

        self.progress_status = limb.model.name()
        LOGGER.info(f'self.progress_status: {self.progress_status}')

        children_limbs_list = hierarchy_dict.get(self._CHILDREN_KEY)
        side = hierarchy_dict.get('side')

        if not isinstance(children_limbs_list, list):
            raise TypeError(f'Expected a children_limbs_list of type {list}, '
                            f'got {type(children_limbs_list)}.')

        for child_structure_dict in children_limbs_list:
            if not isinstance(child_structure_dict, dict):
                raise TypeError(f'Expected a child_structure_dict of type'
                                f' {dict}, got {type(child_structure_dict)}.')
            for child_limb_type, child_limb_dict in child_structure_dict.items():
                limb_creation_dict = child_limb_dict.copy()
                limb_creation_dict.pop(self._CHILDREN_KEY)

                child_limb_settings = self.get_limb_settings(child_limb_type)
                child_limb_settings.set_config(limb_creation_dict)

                child = self.add_child_limb(child_limb_settings, limb)
                # method recursively runs itself
                self.add_recursive_children_limbs(child_limb_dict, child)
                self.progress += 1

    def apply_preset(self, asset_structure_dict):
        """
        Apply an asset preset on self.root_limb_model
        :param asset_structure_dict: asset structure model
        :type asset_structure_dict: dict
        :raises
            MissingRootError: if self.root_pymel_limb is False
        """
        root = self
        root_model = self.root.model
        if not root_model:
            raise MissingRootError('Cannot import an asset structure. Please '
                                   'create an asset root first.')
        root_asset_structure = asset_structure_dict.get(PymonkEnum.ROOT)
        depth = count_key_occurrences(asset_structure_dict, self._CHILDREN_KEY)
        LOGGER.info(f'depth: {depth} {type(depth)}')
        self.emit_progress(progress=1, max_progress=depth,
                           status='Initializing...')
        self.add_recursive_children_limbs(root_asset_structure, root)
        self.progress = 0
        self.progress_status = 'Preset has been successfully applied.'
        
    def get_structure_dict(self, limb, config=True, recursive=False):

        limb_dict = {
            self._CHILDREN_KEY: [self.get_structure_dict(child, config=config,
                                                         recursive=recursive)
                                 for child in limb.children]}
        if config:
            limb_dict.update(limb.config)
        return {limb.type: limb_dict}