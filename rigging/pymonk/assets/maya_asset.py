from collections import OrderedDict

from smks_core.logging import LOGGER, Indent

from smks_core.rigging.pymonk.limbs.maya_limbs.maya_limb import MayaLimb
from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.pymel_limb_exceptions import \
    MissingPymelLimbAttributeError, MissingRootError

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
from smks_core.utils.maya.sides import get_mirror_side_name
from smks_core.utils.maya.xforms import get_mirror_position


class MayaAsset(Asset):

    @classmethod
    def _recursive_get_highest_index(cls, limb, indent=0):
        """
        Return the highest index among limbs and its children's global index
        value.
        :param limb: pymel limbs
        :type limb: self._LIMB_MODEL_TYPE
        :param indent: logging indentation value
        :type indent: int
        :return: highest global_index found in limbs and all of its children.
        :rtype: int
        """
        ind = Indent(indent)
        LOGGER.debug(f'{ind.nt()}Getting highest index from {limb}...')
        global_index = limb.global_index
        LOGGER.debug(f'{ind.nt(1)}{limb}.global_index: {global_index}')
        indexes = [global_index, ]
        for child in limb.children:
            indexes.append(cls._recursive_get_highest_index(child,
                                                            indent=indent + 1))
        LOGGER.debug(f'{ind.nt(1)}indexes: {indexes}')
        return max(indexes)

    def __init__(self, model=None, name=None,
                 naming_convention_name=DEFAULT_NAMING_CONVENTION_NAME):
        # assert model or asset_name, f'Expected either an existing model, or ' \
        #                             f'an asset_name, got: {model}, {asset_name}'
        if name:
            assert isinstance(name, str), \
                f'Expected asset_name of type str, got: {name} of type: '\
                f'{type(name)}.'
        super().__init__(model=model, name=name)
        self._LIMB_TYPE = MayaLimb
        if not self.model:
            self.model = self._create_root_model(
                asset_name=name, naming_convention_name=naming_convention_name)

    def get_initialized_pymel_limb(
            self, limb_type, limb_settings=None, asset_name=None,
            naming_convention_name=DEFAULT_NAMING_CONVENTION_NAME):
        """
        Get a limbs instance of the required limb_type
        :param limb_type: required limbs type
        :type limb_type: str
        :param limb_settings: required limbs settings
        :type limb_settings: LimbSettingsManager
        :param asset_name: asset_name, for Root limbs only (optional)
        :type asset_name: str
        :param naming_convention_name: NamingConvention name
        :type naming_convention_name: str
        :raise TypeError: if limb_type argument is not a string
        :return: Limb instance
        :rtype: Limb
        """
        global_index = self._get_next_global_index()
        if limb_settings is None:
            limb_settings = LimbSettingsManager.get_from_name(limb_type)
        # Get a new pymel_limbs
        limb_model = self._get_limb_model(global_index=global_index,
            core_name=limb_type,
            limb_settings=limb_settings,
            asset_name=asset_name,
            naming_convention_name=naming_convention_name)
        return limb_model

    def _create_root_model(self, asset_name, naming_convention_name):
        root_type = PymonkEnum.ROOT
        root_limb_settings = LimbSettingsManager.get_from_name(
            limb_type=root_type)
        return self.get_initialized_pymel_limb(
            limb_type=root_type,
            limb_settings=root_limb_settings,
            asset_name=asset_name,
            naming_convention_name=naming_convention_name)

    @property
    def name(self):
        LOGGER.info('Returning asset_name...')
        asset_name = self.model.asset_name.get()
        LOGGER.info(f'asset_name: {asset_name}')
        return asset_name

    @property
    def parent(self):
        return None

    @property
    def depth(self):
        return self.recursive_get_depth(self.model)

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
        :return: new child limb (self._LIMB_TYPE)
        """
        child_limb_settings.global_index = self._get_next_global_index()
        return self._LIMB_TYPE(limb_settings=child_limb_settings,
                               parent=parent_limb, position=position)


    def add_structure_children_limbs(self, hierarchy_dict, limb):
        """
        Recursively add children based on given children_structure_dict of
        child_limb_types.
        :param hierarchy_dict: dict describing each children limb_type as a
        key, and a list of dict for grand children {'child_type': [{
        'grand_child_type': []}]}
        :type hierarchy_dict: dict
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
        children_limbs_list = hierarchy_dict.get('children')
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
                limb_creation_dict.pop('children')

                child_limb_settings = self.get_limb_settings(child_limb_type)
                child_limb_settings.__dict__.update(limb_creation_dict)

                child = self.add_child_limb(child_limb_settings, limb)
                self.add_structure_children_limbs(child_limb_dict, child)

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
        self.add_structure_children_limbs(root_asset_structure, root)

    def mirror(self, limb, mirror_vector=(-1, 1, 1), recursive=False):
        """
        Mirrors given limb along given mirror_vector. If the recursive
        argument is set to True, also mirrors all the limb's children
        recursively.
        :param limb: (self._LIMB_TYPE)
        :param mirror_vector: 3d vector (should contain one negative 1 and 2
        positive ones.)
        :param recursive: (bool)
        :return:
        """
        mirror_parent = limb.get_mirror_parent()
        for child in limb.children:
            side = child.side
            if side in PymonkEnum.MIRROR_SIDES:
                mirror_side = get_mirror_side_name(side)
                if mirror_side:
                    mirror_position = get_mirror_position(
                        item=child.model, parent=mirror_parent.model,
                        mirror_vector=mirror_vector)
                    child_limb_settings = self.get_limb_settings(limb.type)
                    global_index = self._get_next_global_index()
                    child_limb_settings.global_index = global_index
                    mirror_child = self.add_child_limb(child_limb_settings,
                                                       mirror_parent,
                                                       position=mirror_position)
            if recursive:
                self.mirror(child, mirror_vector=mirror_vector,
                            recursive=recursive)

    def mirror_all_limbs(self, mirror_vector=(-1, 1, 1)):
        """Mirror all asset limbs (except those with auto_mirror turned off)."""
        self.mirror(self.root, mirror_vector=mirror_vector, recursive=True)
