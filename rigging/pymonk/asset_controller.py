from six import string_types

from collections import OrderedDict

from smks_core.logging import LOGGER, Indent
from smks_core.naming_conventions import DEFAULT_NAMING_CONVENTION_NAME

from smks_core.utils.maya.xforms import get_mirror_position, set_world_matrix
from smks_core.utils.maya.joints import get_joint_radius
from smks_core.utils.maya.xforms import get_world_matrix

from smks_core.rigging.pymonk.asset_properties import AssetProperties
from smks_core.rigging.pymonk.pymonk_enum import PymonkEnum

from smks_core.rigging.pymonk.maya_limb.pymel_limb_exceptions import \
    NoMirrorLimbError, MissingRootError
from smks_core.rigging.pymonk.limb_settings import LimbSettings


class AssetController(AssetProperties):
    """
    Methods to build and edit Pymonk Asset structures:
    - get_initialized_pymel_limb
    - mirror_asset_limbs
    - apply_preset
    - create_asset_rig
    """

    def __init__(self):
        super(AssetController, self).__init__()

    def get_initialized_pymel_limb(
            self, limb_type, limb_settings=None, pymel_limb=None,
            asset_name=None,
            naming_convention_name=DEFAULT_NAMING_CONVENTION_NAME):
        """
        Get a limb instance of the required limb_type
        :param limb_type: required limb type
        :type limb_type: str
        :param limb_settings: required limb settings
        :type limb_settings: LimbSettings
        :param pymel_limb: pymel_limb instance (optional)
        :type pymel_limb: PymelLimb
        :param asset_name: asset_name, for Root limb only (optional)
        :type asset_name: str
        :param naming_convention_name: NamingConvention name
        :type naming_convention_name: str
        :raise TypeError: if limb_type argument is not a string
        :return: Limb instance
        :rtype: Limb
        """
        if pymel_limb is None:
            # limb_settings = self._get_limb_settings(limb_type)

            global_index = self._get_next_global_index()
            # new_limb_increment = rename_limbs_of_type(limb_type)

            if limb_settings is None:
                limb_settings = LimbSettings.get_from_name(limb_type)
            LOGGER.debug(f'limb_settings: {limb_settings}')
            # Get a new pymel_limb
            pymel_limb = self._get_pymel_limb(
                global_index=global_index,
                core_name=limb_type,
                limb_settings=limb_settings,
                asset_name=asset_name,
                naming_convention_name=naming_convention_name)
        else:
            raise ValueError('Returning None')
        return pymel_limb

    def get_asset_depth(self):
        """
        Get an asset depth by running recursive method get_depth starting from
        root_pymel_limb
        """
        return self.recursive_get_depth(self.root_pymel_limb)

    @classmethod
    def get_default_pymel_limb_local_position(cls, child_pymel_limb,
                                              parent_pymel_limb):
        """
        Get default pymel_limb local position calculated from child_offset +
        parent_length * parent_direction
        :param child_pymel_limb: child PymelLimb to place
        :type child_pymel_limb: PymelLimb
        :param parent_pymel_limb: parent PymelLimb to calculate position from
        :type parent_pymel_limb: PymelLimb
        :return: 3D vector for default limb position
        :rtype: list
        """
        child_pymel_limb_type = child_pymel_limb.otherType.get()
        child_limb_settings = cls.get_limb_settings(child_pymel_limb_type)
        # Place new child_pymel_limb
        offset = child_limb_settings.offset
        # get parent limb_settings from pymel_limb
        if parent_pymel_limb:
            LOGGER.debug(f'parent_pymel_limb: {parent_pymel_limb}')
            parent_limb_settings = LimbSettings.get_from_pymel_limb(
                parent_pymel_limb)
            LOGGER.debug(f'parent_limb_settings: {parent_limb_settings}')
            parent_length = parent_limb_settings.length
            parent_direction = parent_limb_settings.direction
        else:
            parent_length = 0
            parent_direction = [0, 0, 0]
        # get new child_pymel_limb position
        LOGGER.debug(f'offset: {offset}')
        LOGGER.debug(f'parent_length: {offset}')
        LOGGER.debug(f'parent_direction: {parent_direction}')
        return [
            o + parent_length * pd for o, pd in zip(offset, parent_direction)]

    @classmethod
    def get_mirror_side(cls, pymel_limb):
        """
        Get the opposite side from given pymel_limb's.
        :param pymel_limb: PymelLimb to mirror side of.
        :type pymel_limb: PymelLimb
        :return: opposite side name
        :rtype: str
        """
        side_name = pymel_limb.get_side_name()
        LOGGER.debug(f'side_name: {side_name}')
        LOGGER.debug('PymonkEnum.SIDES:')
        for i, _ in enumerate(PymonkEnum.SIDES):
            LOGGER.debug('- {}: {}'.format(i, _))
        try:
            index = PymonkEnum.SIDES.index(side_name)
        except ValueError as e:
            LOGGER.error(str(e))
            LOGGER.warning(f'{pymel_limb} is not sided and will be returned  '
                           f'has a mirror side')
            return side_name
        LOGGER.debug(f'index: {index}')
        mirror_index = 1 - index
        LOGGER.debug(f'mirror_index: {mirror_index}')
        return PymonkEnum.SIDES[mirror_index]

    @classmethod
    def get_mirror_pymel_limb(cls, pymel_limb, ignore_increment=False):
        """
        Return a pymel_limb with the same type and increment as given
        pymel_limb, but opposite side. If given pymel limb is center sided,
        it will be simply returned.
        :param pymel_limb: pymel_limb to be mirrored
        :type pymel_limb: PymelLimb
        :param ignore_increment: True if increment should matched of False.
        :type ignore_increment: bool
        :return: mirror pymel limb
        :rtype: PymelLimb
        """
        ind = Indent(0)
        LOGGER.info(f'{ind.nt()}Getting mirror pymel limbs...')
        LOGGER.info(f'{ind.nt(1)}pymel_limb: {pymel_limb}')
        limb_type = pymel_limb.otherType.get()
        LOGGER.info(f'{ind.nt(1)}limb_type: {limb_type}')
        mirror_side_name = cls.get_mirror_side(pymel_limb)
        limb_increment = pymel_limb.increment.get()
        LOGGER.info(f'{ind.nt(1)}mirror_side_name: {mirror_side_name}')
        LOGGER.info(f'{ind.nt(1)}limb_increment: {limb_increment}')
        if ignore_increment:
            mirror_pymel_limbs = cls.get_pymel_limbs_of_type(
                limb_type, side=mirror_side_name, increment=None)
        else:
            mirror_pymel_limbs = cls.get_pymel_limbs_of_type(
                limb_type, side=mirror_side_name, increment=limb_increment)
        LOGGER.info(f'{ind.nt(2)}mirror_pymel_limbs: {mirror_pymel_limbs}')
        if not mirror_pymel_limbs:
            raise NoMirrorLimbError(f'{ind.nt(3)}Could not find any mirror '
                                    f'pymel_limb from {pymel_limb}.')
        if len(mirror_pymel_limbs) > 1:
            raise IndexError(f'{ind.nt(3)}Expected only 1 mirror pymel_limb, '
                             f'got {len(mirror_pymel_limbs)}')
        return mirror_pymel_limbs[0]

    @classmethod
    def get_mirror_parent(cls, pymel_limb):
        """
        Get a mirror PymelLimb with similar attribute settings but opposite
        side.
        :param pymel_limb: PymelLimb so be mirrored
        :type pymel_limb: PymelLimb
        :return: mirror PymelLimb with a different side
        :rtype: PymelLimb
        """
        if pymel_limb.is_sided:
            try:
                return cls.get_mirror_pymel_limb(pymel_limb)
            except NoMirrorLimbError as e:
                LOGGER.warning(str(e))
                return cls.get_mirror_pymel_limb(pymel_limb,
                                                 ignore_increment=True)
        else:
            return pymel_limb

    @classmethod
    def set_pymel_limb_position(cls, child_pymel_limb, parent_pymel_limb,
                                position=None):
        """
        Set given child_pymel_limb's local position to given position if any,
        or to default_position.
        :param child_pymel_limb: child PymelLimb to change position of.
        :type child_pymel_limb: PymelLimb
        :param parent_pymel_limb: parent PymelLimb to calculate local
        position from.
        :type parent_pymel_limb: PymelLimb
        :param position: new 3D vector world position.
        :type position: list, tuple
        :return: new local position
        :rtype: list, tuple
        """
        if position is None:
            local_position = cls.get_default_pymel_limb_local_position(
                child_pymel_limb, parent_pymel_limb)
        else:
            local_position = position
        child_pymel_limb.t.set(*local_position)
        return local_position

    def add_child_limb_of_type(
            self, parent_pymel_limb, child_limb_settings,
            position=None, indent=0):
        """
        Create a new child_pymel_limb and parent it as a child of given limb
        :param parent_pymel_limb: PymelLimb instance to be parent of the new
        child_limb
        :type parent_pymel_limb: PymelLimb
        :param child_limb_settings: BaseLimb instance
        :type child_limb_settings: BaseLimb
        :param position: optional 3D vector position for new PymelLimb
        :type position: tuple, list
        :param indent: logging indent
        :type indent: int
        """
        ind = Indent(indent)
        LOGGER.info(f'{ind.nt()}Adding child limb of type...')
        LOGGER.info(f'{ind.nt(1)}parent_pymel_limb: {parent_pymel_limb}')
        LOGGER.info(f'{ind.nt(1)}child_limb_settings.limb_type:'
                    f' {child_limb_settings.limb_type}')
        LOGGER.info(f'{ind.nt(1)}child_limb_settings: {child_limb_settings}')
        LOGGER.debug(f'{ind.nt(1)}position: {position}')
        LOGGER.info(f'{ind.nt(1)}child_limb_settings.side: '
                     f'{child_limb_settings.side}')

        # LOGGER.debug(f'{ind.nt(1)}indent: {indent}')
        # LOGGER.info(f'{ind.nt(1)}increment: {increment}')

        child_pymel_limb = self.get_initialized_pymel_limb(
            limb_type=child_limb_settings.limb_type,
            limb_settings=child_limb_settings)
        LOGGER.debug(f'{ind.nt(2)}child_pymel_limb: {child_pymel_limb}')
        LOGGER.info(f'{ind.nt(3)}child_pymel_limb.get_side_name(): '
                     f'{child_pymel_limb.get_side_name()}')
        # Make new_child_limb an actual child of limb
        if parent_pymel_limb:
            child_pymel_limb.setParent(parent_pymel_limb)

        # Place new child_pymel_limb at position
        self.set_pymel_limb_position(
            child_pymel_limb, parent_pymel_limb, position=position)
        return child_pymel_limb

    @staticmethod
    def _check_dict_data(child_limb_type, child_side,
                         grand_children_dicts_list):
        """
        Check given child_limb_type and grand_children_dicts_list types.
        :param child_limb_type: limb type name
        :type child_limb_type: str
        :param grand_children_dicts_list: list of dicts
        :type grand_children_dicts_list: list
        :raises:
            TypeError: if child_limb_type is not a str or
            grand_children_dicts_list is not a dict
        """
        settings = (
            ('child_limb_type', child_limb_type, string_types),
            ('child_side', child_side, string_types),
            ('grand_children_dicts_list', grand_children_dicts_list, list),
        )
        for label, input_value, expected_type in settings:
            if not isinstance(input_value, expected_type):
                raise TypeError(
                    f'Expected a {label} of type {expected_type}, '
                    f'got {type(input_value)}.')

    def recursive_add_structure_children_limbs(self, pymel_limb,
                                               pymel_dict,
                                               indent=0):
        """
        Recursively add children based on given children_structure_dict of
        child_limb_types.
        :param pymel_limb: PymelLimb instance to add children to
        :type pymel_limb: PymelLimb
        :param pymel_dict: dict describing each children
        limb_type as a key, and a list of dict for grand children
        {'child_type': [{'grand_child_type': []}]}
        :type pymel_dict: dict
        :param indent: logging indent
        :type indent: int
        :raise TypeError: if given children_structure_dict is not a dict
        :raise TypeError: if child_limb_type key of children_structure_dict is
        not a string
        :raise TypeError: if grand_children_dicts_list value of
        children_structure_dict is not a list
        """
        ind = Indent(indent)

        LOGGER.info(f'{ind.nt()}pymel_limb: {pymel_limb}')
        if not isinstance(pymel_dict, (dict, OrderedDict)):
            raise TypeError(f'Expected {(dict, OrderedDict)}, got'
                            f' {type(pymel_dict)}.')
        LOGGER.info(f'{ind.nt(1)}pymel_dict: {pymel_dict}')

        children_limbs_list = pymel_dict.get('children')
        LOGGER.info(f'{ind.nt(1)}children_limbs_list: {children_limbs_list}')

        side = pymel_dict.get('side')
        LOGGER.info(f'{ind.nt()}side: {side}')

        if not isinstance(children_limbs_list, list):
            raise TypeError(f'Expected a children_limbs_list of type {list}, '
                            f'got {type(children_limbs_list)}.')

        for child_structure_dict in children_limbs_list:
            if not isinstance(child_structure_dict, dict):
                raise TypeError(f'Expected a child_structure_dict of type'
                                f' {dict}, got {type(child_structure_dict)}.')
            for child_limb_type, child_limb_dict in \
                    child_structure_dict.items():
                # child_side = child_limb_dict.get('side')
                # increment = child_limb_dict.get('increment')

                LOGGER.debug(f'{ind.nt(2)}Adding child_limb of type'
                             f' {child_limb_type} ...')
                limb_creation_dict = child_limb_dict.copy()
                limb_creation_dict.pop('children')

                child_limb_settings = self.get_limb_settings(child_limb_type)
                child_limb_settings.__dict__.update(limb_creation_dict)

                child_pymel_limb = self.add_child_limb_of_type(
                    pymel_limb, child_limb_settings)
                LOGGER.debug(f'{ind.nt(3)}child_pymel_limb: {child_pymel_limb}')
                self.recursive_add_structure_children_limbs(
                    child_pymel_limb, child_limb_dict)

    def recursive_get_asset_structure(self, pymel_limb, extended=True):
        """
        Recursively return a dict with pymel_limb as key and a list of it's
        children as value.
        :param pymel_limb:
        :type pymel_limb:
        :param extended: True to get a maximum information from each limb,
        such as precise offset and length.
        :type extended: bool
        :return: asset structure dict {root: [{child1: []}, {child2_ []}]}
        :rtype: dict
        """
        limb_settings = {
            'children': [
                self.recursive_get_asset_structure(child, extended=extended)
                for child in pymel_limb.get_children()
            ]
        }
        if extended:
            limb_settings.update(pymel_limb.get_limb_settings())
        return {pymel_limb.otherType.get(): limb_settings}

    @classmethod
    def recursive_get_guides_matrix(cls, pymel_limb):
        matrices_dict = OrderedDict()
        for guide in pymel_limb.get_guides_for_placement():
            if guide:
                LOGGER.info(f'Getting world matrix from guide {guide}...')
                matrices_dict[guide.name()] = get_world_matrix(guide)
                LOGGER.info(f'    matrices_dict[guide.name()]: '
                            f'{matrices_dict[guide.name()]}')
        for guide_joint in pymel_limb.get_guide_joints():
            if guide_joint:
                LOGGER.info(f'Getting radius from guide_joint {guide_joint}...')
                matrices_dict[guide_joint.name()] = get_joint_radius(
                    guide_joint)
        for child in pymel_limb.get_children():
            matrices_dict.update(cls.recursive_get_guides_matrix(child))

        return matrices_dict

    def recursive_build_limb_guides(self, pymel_limb):
        """
        Create the guides of the given pymel limb and the guides
        of all its children
        """
        self.build_limb_guides(pymel_limb)
        children_limbs = pymel_limb.get_children()
        for child_limb in children_limbs:
            self.recursive_build_limb_guides(child_limb)

    def mirror_limb(self, pymel_limb, mirror_vector=(-1, 1, 1), indent=0):
        parent_limb = pymel_limb.get_parent()
        mirror_parent = self.get_mirror_parent(parent_limb)
        mirror_side = self.get_mirror_side(pymel_limb)
        mirror_position = get_mirror_position(
            item=pymel_limb, parent=mirror_parent,
            mirror_vector=mirror_vector)
        self.add_child_mirror_limb_from_pymel_limb(
            pymel_limb,
            mirror_parent,
            mirror_side=mirror_side,
            mirror_position=mirror_position,
            mirror_vector=mirror_vector)

    def recursive_mirror_limb_guides(self, pymel_limb,
                                     from_side=PymonkEnum.LEFT,
                                     mirror_vector=(-1, 1, 1),
                                     custom_shapes=False, indent=0):
        ind = Indent(indent)
        if pymel_limb.is_sided:
            side_name = pymel_limb.get_side_name()
            if side_name == from_side:
                LOGGER.debug(f'{ind.nt()}{pymel_limb} is from side {from_side} '
                             f'and will be mirrored...')
                self.mirror_limb_guides(pymel_limb, mirror_vector=mirror_vector,
                                        custom_shapes=custom_shapes,
                                        indent=indent + 1)
            else:
                LOGGER.debug(f'{ind.nt()}{pymel_limb}is not from side'
                             f' {from_side} and will be ignored...')
        children_limbs = pymel_limb.get_children()
        for child_limb in children_limbs:
            LOGGER.debug(f'{ind.nt(1)}running recursive_mirror_limb_guides '
                         f'on child_limb: {child_limb}...')
            self.recursive_mirror_limb_guides(child_limb,
                                              from_side=from_side,
                                              mirror_vector=mirror_vector,
                                              custom_shapes=custom_shapes,
                                              indent=indent + 1)

    def recursive_build_limb_mod(self, pymel_limb):
        """
        Recursive function that loops onto itself to ask every limb and all
        of its children to create their geometries (Caution: Not every limb
        has the ability to create geometry)
        :param pymel_limb: pymel limb to start building mod from
        :type pymel_limb: PymelLimb
        """
        self.build_limb_mod(pymel_limb)
        children_limbs = pymel_limb.get_children()
        for child_limb in children_limbs:
            self.recursive_build_limb_mod(child_limb)

    def recursive_build_limb_rig(self, pymel_limb):
        """
        Recursive function that loops onto itself to ask every limb and all
        of their children to create their own rig
        :param pymel_limb: pymel limb to start building rig from
        :type pymel_limb: PymelLimb
        """
        self.build_limb_rig(pymel_limb)
        children_limbs = pymel_limb.get_children()
        for child_limb in children_limbs:
            self.recursive_build_limb_rig(child_limb)

    @staticmethod
    def _check_mirrored_aim_vector(child_limb, mirror_child_limb):
        """

        :param child_limb:
        :type child_limb:
        :param mirror_child_limb:
        :type mirror_child_limb:
        :raises:
            ValueError: if both aim vectors are identical
        """
        source_aim_vector = child_limb.aim_vector.get()
        mirror_aim_vector = mirror_child_limb.aim_vector.get()
        expected_aim_vector = tuple([-1 * _ for _ in source_aim_vector])
        if mirror_aim_vector != expected_aim_vector:
            raise ValueError(f'Expected mirror aim_vector {expected_aim_vector}'
                             f' from {source_aim_vector}, '
                             f'got {mirror_aim_vector}.')

    @staticmethod
    def _check_mirrored_up_vector(child_limb, mirror_child_limb):
        source_up_vector = child_limb.up_vector.get()
        mirror_up_vector = mirror_child_limb.up_vector.get()
        expected_up_vector = tuple([-1 * _ for _ in source_up_vector])
        if mirror_up_vector != expected_up_vector:
            raise ValueError(f'Expected mirror aim_vector {expected_up_vector}'
                             f' from {source_up_vector}, '
                             f'got {mirror_up_vector}.')

    def recursive_mirror_limbs(self, pymel_limb, mirror_vector=(-1, 1, 1),
                               indent=0):
        """
        Recursively mirror any sided limb starting from given pymel_limb and
        extending to all of its children
        :param pymel_limb: pymel_limb to mirror from
        :type pymel_limb: PymelLimb
        :param mirror_vector: 3d vector with one negative axis
        :type mirror_vector: tuple, list
        :param indent: logging indent depth
        :type indent: int
        """
        ind = Indent(indent)
        LOGGER.info('mirroring pymel_limb: {} ...'.format(pymel_limb))
        # get mirror parent
        mirror_parent = self.get_mirror_parent(pymel_limb)
        LOGGER.info('{}mirror_parent: {}'.format(ind.nt(1), mirror_parent))

        # get list of children
        children_limbs = pymel_limb.get_children()
        for child_limb in children_limbs:
            # get each child side
            child_side_name = child_limb.get_side_name()
            # if child is sided
            if child_side_name in PymonkEnum.SIDES:
                # get mirror side
                mirror_side = self.get_mirror_side(child_limb)
                LOGGER.info('mirror_side: {}'.format(mirror_side))

                # get mirror position
                mirror_position = get_mirror_position(
                    item=child_limb, parent=mirror_parent,
                    mirror_vector=mirror_vector)
                LOGGER.info('{}mirror_position: {}'.format(ind.nt(2),
                            mirror_position))

                # try to get the mirror child limb
                try:
                    # Mirror child pymel_limb already exists
                    mirror_child_limb = self.get_mirror_pymel_limb(child_limb)
                    LOGGER.info(f'mirror_child_limb: {mirror_child_limb}')
                except NoMirrorLimbError as e:
                    # mirror child pymel_limb_exists does not exist yet
                    LOGGER.info('{}, adding a new one...'.format(str(e)))
                    mirror_child_limb = \
                        self.add_child_mirror_limb_from_pymel_limb(
                            child_limb,
                            mirror_parent,
                            mirror_side=mirror_side,
                            mirror_position=mirror_position,
                            mirror_vector=mirror_vector)

                mirror_child_limb.symmetries(child_limb)
                self._check_mirrored_aim_vector(child_limb, mirror_child_limb)
                self._check_mirrored_up_vector(child_limb, mirror_child_limb)

            self.recursive_mirror_limbs(child_limb)

    def recursive_delete_limbs(self, pymel_limb):
        """
        Recursively delete all pymel limb's children and pymel_limb last.
        :param pymel_limb:
        :type pymel_limb:
        :return:
        :rtype:
        """
        for child in pymel_limb.get_children():
            self.recursive_delete_limbs(child)
        self.delete_limb(pymel_limb)

    def create_asset(self, asset_name, naming_convention_name):
        """
        Check if no asset_root already exists in the scene. If not,
        ask user to input a new original character name and order model to
        create a new character instance named accordingly.
        Triggers character representation in the graph view as well.
        """
        limb_type = PymonkEnum.ROOT
        root_limb_settings = LimbSettings.get_from_name(limb_type=limb_type)
        root_limb = self.get_initialized_pymel_limb(
            limb_type=limb_type,
            limb_settings=root_limb_settings,
            pymel_limb=None,
            asset_name=asset_name,
            naming_convention_name=naming_convention_name,
        )
        if not self.root_pymel_limb:
            raise RuntimeError('Missing Root Pymel Limb after creating asset.')
        return root_limb

    def apply_preset(self, asset_structure_dict):
        """
        Apply an asset preset on self.root_pymel_limb
        :param asset_structure_dict: asset structure dict
        :type asset_structure_dict: dict
        """
        if not self.root_pymel_limb:
            raise MissingRootError('Cannot import an asset structure. Please '
                                   'create an asset root first.')
        root_asset_structure = asset_structure_dict.get('root')
        self.recursive_add_structure_children_limbs(self.root_pymel_limb,
                                                    root_asset_structure)

    def get_asset_structure(self, extended=True):
        return self.recursive_get_asset_structure(self.root_pymel_limb,
                                                  extended=extended)

    def get_guides_matrix(self):
        return self.recursive_get_guides_matrix(self.root_pymel_limb)

    def recursive_set_guides_matrix(self, limb, matrix_dict):
        if not isinstance(matrix_dict, (dict, OrderedDict)):
            raise TypeError(f'Expected a matrix_dict of type'
                            f' {(dict, OrderedDict)}, got {type(matrix_dict)}')
        for guide in limb.get_guides_for_placement():
            if guide:
                matrix = matrix_dict.get(guide.name())
                if matrix:
                    set_world_matrix(guide, matrix)
        for jnt in limb.get_guide_joints():
            radius = matrix_dict.get(jnt.name())
            if radius:
                jnt.radius.set(radius)
        for child in limb.get_children():
            self.recursive_set_guides_matrix(child, matrix_dict)

    def add_child_mirror_limb_from_pymel_limb(
            self, child_limb, parent_pymel_limb, mirror_side,
            mirror_position, mirror_vector=None, indent=0):
        """
        Create a new PymelLimb with mirrored features from given PymelLimb
        :param child_limb:
        :type child_limb: PymelLimb
        :param parent_pymel_limb:
        :type parent_pymel_limb: PymelLimb
        :param mirror_side: mirror side name
        :type mirror_side: str
        :param mirror_position: 3D vector position
        :type mirror_position: tuple, list
        :param mirror_vector: 3D mirror vector
        :type mirror_vector: tuple, list
        :param indent: logging indent
        :type indent: int
        """
        ind = Indent(indent)

        # create a mirror child
        LOGGER.debug(f'{ind.nt(2)}Creating a mirror child...')
        child_limb_type = child_limb.otherType.get()
        child_limb_settings = self.get_limb_settings(child_limb_type)
        child_limb_settings.set_side(mirror_side)

        LOGGER.info(f'child_limb_settings: {child_limb_settings}')

        mirror_child_limb = self.add_child_limb_of_type(
            parent_pymel_limb=parent_pymel_limb,
            child_limb_settings=child_limb_settings,
            position=mirror_position,
            # side=mirror_side,
            # mirror_vector=mirror_vector,
            # increment=child_limb.increment.get()
        )
        LOGGER.debug(f'{ind.nt(2)}mirror_child_limb: {mirror_child_limb}')

        # # Place new child_pymel_limb at position
        # self.set_pymel_limb_position(
        #     mirror_child_limb, parent_pymel_limb, position=mirror_position)
        return mirror_child_limb

    def mirror_limb_guides(self, pymel_limb, mirror_vector=(-1, 1, 1),
                           custom_shapes=False, indent=0):
        """
        Get the mirror_pymel_limb from given pymel_limb and mirror the
        guide's position
        :param pymel_limb:
        :type pymel_limb:
        :param mirror_vector: optional mirror 3d vector, default is -x
        :type mirror_vector: tuple, list
        :param custom_shapes: True to mirror custom shapes control vertices
        position, False to keep the makeNurbCircle.radius attribute connected.
        :type custom_shapes: bool
        """
        ind = Indent(indent)
        LOGGER.debug(f'{ind.nt()}Mirroring limb_guides from {pymel_limb} '
                     f'through mirror_vector {mirror_vector}...')
        # Create an instance of GuideBuilder
        limb_settings = LimbSettings.get_from_pymel_limb(pymel_limb)
        guide_builder = limb_settings.get_guide_builder(pymel_limb)

        # Ask the guide_builder to create the guides
        mirror_pymel_limb = self.get_mirror_pymel_limb(pymel_limb)
        guide_builder.mirror_limb_guides(mirror_pymel_limb, mirror_vector,
                                         custom_shapes=custom_shapes)

    @staticmethod
    def delete_limb_mod(pymel_limb):
        pass
