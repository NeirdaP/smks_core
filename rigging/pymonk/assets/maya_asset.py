from collections import OrderedDict

from smks_core.logging import LOGGER, Indent

from smks_core.naming_conventions import DEFAULT_NAMING_CONVENTION_NAME

from smks_core.utils.maya.xforms import get_mirror_position
from smks_core.utils.maya.sides import get_mirror_side_name

from smks_core.rigging.pymonk.settings.pymonk_enum import PymonkEnum

from smks_core.rigging.pymonk.limbs.maya_limbs.maya_limb import MayaLimb
from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.pymel_limb_exceptions import \
    (MissingPymelLimbAttributeError, MissingRootError, NoMirrorLimbError, )
from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.\
    pymel_limb_attributes import AttributesEnum as Ae
from smks_core.rigging.pymonk.limbs.settings import LimbSettingsManager

from smks_core.rigging.pymonk.assets.asset import Asset
from smks_core.utils.python.decorators import measure_elapsed_time
from smks_core.utils.python.dict_tools import dict_depth, count_key_occurrences


class MayaAsset(Asset):

    def __init__(self, model=None, name=None,
                 naming_convention_name=DEFAULT_NAMING_CONVENTION_NAME):
        if name:
            assert isinstance(name, str), \
                f'Expected asset_name of type str, got: {name} of type: ' \
                f'{type(name)}.'
        super().__init__(model=model, name=name)
        self._LIMB_TYPE = MayaLimb

        if not self.model:
            self.model = self._create_root_model(
                asset_name=name, naming_convention_name=naming_convention_name)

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

    @classmethod
    def _check_mirrored_vector(cls, child_limb, mirror_child_limb, attribute):
        """

        :param child_limb:
        :type child_limb:
        :param mirror_child_limb:
        :type mirror_child_limb:
        :raises:
            ValueError: if both aim vectors are identical
        """
        source_vector = child_limb.get_attribute_value(attribute)
        mirror_vector = mirror_child_limb.get_attribute_value(attribute)
        expected_vector = tuple([-1 * _ for _ in source_vector])
        if mirror_vector != expected_vector:
            raise ValueError(f'Expected mirror {attribute} {expected_vector} '
                             f'from {source_vector}, got {mirror_vector}.')

    @classmethod
    def _check_mirrored_aim_vector(cls, child_limb, mirror_child_limb):
        cls._check_mirrored_vector(child_limb, mirror_child_limb, Ae.AIM_VECTOR)

    @classmethod
    def _check_mirrored_up_vector(cls, child_limb, mirror_child_limb):
        cls._check_mirrored_vector(child_limb, mirror_child_limb, Ae.UP_VECTOR)

    def _get_max_global_index(self):
        max_global_index = self._recursive_get_highest_index(self)
        LOGGER.debug(f'max_global_index: {max_global_index}')
        return max_global_index

    def _create_root_model(self, asset_name, naming_convention_name):
        root_type = PymonkEnum.ROOT
        root_limb_settings = LimbSettingsManager.get_from_name(
            limb_type=root_type)
        return self.get_initialized_pymel_limb(
            limb_type=root_type,
            limb_settings=root_limb_settings,
            asset_name=asset_name,
            naming_convention_name=naming_convention_name)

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

    def add_handler(self, handler):
        self.handlers.append(handler)
        LOGGER.info(f'asset {self} now has {len(self.handlers)} handlers:'
                    f' {self.handlers}')

    def remove_handler(self, handler):
        self.handlers.remove(handler)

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
    def parent(self):
        return None

    @property
    def depth(self):
        return self.recursive_get_depth()

    @property
    def background_path(self):
        try:
            return self.get_attribute_value(Ae.BACKGROUND_PATH)
        except MissingPymelLimbAttributeError:
            return None

    @background_path.setter
    def background_path(self, path):
        bg_attr_model = Ae.BACKGROUND_PATH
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
            return self.get_attribute_value(Ae.BACKGROUND_POS)
        except MissingPymelLimbAttributeError:
            return None

    @background_pos.setter
    def background_pos(self, path):
        bg_attr_model = Ae.BACKGROUND_POS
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
            return self.get_attribute_value(Ae.BACKGROUND_SCALE)
        except MissingPymelLimbAttributeError:
            return None

    @background_scale.setter
    def background_scale(self, pos):
        bg_attr_model = Ae.BACKGROUND_SCALE
        try:
            attr = self.get_attribute(bg_attr_model)
            LOGGER.info(f'attr1: {attr}')
        except MissingPymelLimbAttributeError:
            attr = self.add_limb_attribute(bg_attr_model)
            LOGGER.info(f'attr2: {attr}')
        attr.set(pos)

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
        depth = count_key_occurrences(asset_structure_dict, 'children')
        LOGGER.info(f'depth: {depth} {type(depth)}')
        self.emit_progress(progress=1, max_progress=depth,
                           status='Initializing...')
        self.add_structure_children_limbs(root_asset_structure, root)
        self.progress = 0
        self.progress_status = 'Preset has been successfully applied.'

    def add_mirror_limb(self, original_limb, mirror_side, original_parent,
                        mirror_vector=(-1, 1, 1)):
        """
        Identify a mirror parent from given original_limb and add a new
        mirror child to it with same settings as original_limb,
        but a mirrored side and position.
        :param original_limb: (MayaLimb)
        :param mirror_side: mirror side name (str)
        :param original_parent: (MayaLimb)
        :param mirror_vector: mirror vector to compute mirror position (
        tuple, list)
        :return: new mirror limb (MayaLimb)
        """
        mirror_parent = original_parent.get_mirror_parent()
        mirror_position = get_mirror_position(item=original_limb.model,
                                              parent=mirror_parent.model,
                                              mirror_vector=mirror_vector)
        child_limb_settings = self.get_limb_settings(original_limb.type)
        global_index = self._get_next_global_index()
        child_limb_settings.global_index = global_index
        child_limb_settings.set_side(mirror_side)
        new_mirror_child = self.add_child_limb(child_limb_settings,
                                               mirror_parent,
                                               position=mirror_position)
        mirror_child = original_limb.get_mirror_limb()
        if mirror_child.model != new_mirror_child.model:
            raise RuntimeError(f'Expected mirror_child: {new_mirror_child}, '
                               f'got: {mirror_child}.')
        return mirror_child

    def mirror(self, limb, mirror_vector=(-1, 1, 1), recursive=False):
        """
        Mirror the children of the given limb along the specified mirror_vector,
        provided a mirror_side can be found for each child. Centered limbs are
        ignored. If recursive is set to True, this operation is performed
        recursively on all children of the limb.

        :param limb: The limb to mirror (self._LIMB_TYPE)
        :param mirror_vector: A 3D vector with one negative value and two positive
                            values. Default is (-1, 1, 1).
        :param recursive: A boolean indicating whether to mirror children recursively.
                         Default is False.
        :return: None
        """
        for child in limb.children:
            side = child.side
            if side in PymonkEnum.MIRROR_SIDES:
                mirror_side = get_mirror_side_name(side)
                if mirror_side:
                    try:
                        mirror_child = child.get_mirror_limb()
                    except NoMirrorLimbError:
                        mirror_child = self.add_mirror_limb(
                            original_limb=child, mirror_side=mirror_side,
                            original_parent=limb, mirror_vector=mirror_vector)
                    mirror_child.symmetries(child)
                    self._check_mirrored_aim_vector(child, mirror_child)
                    self._check_mirrored_up_vector(child, mirror_child)

            if recursive:
                self.mirror(child, mirror_vector=mirror_vector,
                            recursive=recursive)

    @measure_elapsed_time
    def mirror_all_limbs(self, mirror_vector=(-1, 1, 1)):
        """Mirror all asset limbs (except those with auto_mirror turned off)."""
        self.emit_progress(progress=1, max_progress=self.depth,
                           status='Initializing...')
        self.mirror(self.root, mirror_vector=mirror_vector, recursive=True)
        self.progress = 0
        self.progress_status = 'All limbs have been mirrored.'

    def build_all_guides(self):
        """Build all asset guides."""
        self.emit_progress(progress=1, max_progress=self.depth,
                           status='Initializing...')
        self.root.build_guides(recursive=True)
        self.progress_status = 'Guide have been successfully built.'

    def delete_all_guides(self):
        """Delete all asset guides."""
        self.emit_progress(progress=1, max_progress=self.depth,
                           status='Initializing...')
        self.root.delete_guides(recursive=True)
        self.progress_status = 'Guide have been successfully deleted.'

    def delete_all_limbs(self):
        self.root.delete_limb(recursive=True)