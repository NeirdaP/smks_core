from six import string_types

import pymel.core as pm

from smks_core.logging import LOGGER, Indent
from smks_core.naming_conventions import DEFAULT_NAMING_CONVENTION_NAME
from smks_core.naming_conventions import get_convention
from smks_core.rigging.pymonk.asset_properties import AssetProperties

from smks_core.utils.maya.xforms import get_mirror_position

from smks_core.rigging.pymonk.pymonk_enum import PymonkEnum

from smks_core.rigging.pymonk.maya_limb.pymel_limb_exceptions import \
    ExistingRootError, MissingGuidesError
from smks_core.rigging.pymonk.maya_limb.pymel_limb_exceptions import \
    NoMirrorLimbError
from smks_core.rigging.pymonk.limb_settings import LimbSettings
from smks_core.rigging.automonk.character_sets import create_character_sets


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
        :return:
        :rtype:
        """
        child_pymel_limb_type = child_pymel_limb.otherType.get()
        child_limb_settings = cls._get_limb_settings(child_pymel_limb_type)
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
    def set_pymel_limb_position(cls, child_pymel_limb, parent_pymel_limb,
                                position=None):
        child_pymel_limb.t.set(
            *cls.get_default_pymel_limb_local_position(
                child_pymel_limb, parent_pymel_limb) if position is None
            else position)

    def add_child_limb_of_type(
            self, parent_pymel_limb, child_limb_type, position=None,
            side=None, mirror_vector=None,
            indent=0):
        """
        Create a new child_pymel_limb and parent it as a child of given limb
        :param parent_pymel_limb: PymelLimb instance to be parent of the new
        child_limb
        :type parent_pymel_limb: PymelLimb
        :param child_limb_type: limb type name
        :type child_limb_type: str
        :param position: 3 dimensional position
        :type position: list of floats
        :param side: limb side name
        :type side: str
        :param mirror_vector: limb side name
        :type mirror_vector: str
        :param indent: logging indent
        :type indent: int
        """
        ind = Indent(indent)
        LOGGER.debug(f'{ind.nt()}Adding child limb of type...')
        LOGGER.debug(f'{ind.nt(1)}parent_pymel_limb: {parent_pymel_limb}')
        LOGGER.debug(f'{ind.nt(1)}child_limb_type: {child_limb_type}')
        LOGGER.debug(f'{ind.nt(1)}position: {position}')
        LOGGER.debug(f'{ind.nt(1)}side: {side}')
        LOGGER.debug(f'{ind.nt(1)}indent: {indent}')

        ind = Indent(indent)
        # Check that given limb is a PymelLimb instance
        # self.check_pymel_limb(pymel_limb)
        child_limb_settings = self._get_limb_settings(child_limb_type)
        if side:
            child_limb_settings.side = side
        if mirror_vector:
            # Mirror both direction and up direction
            child_limb_settings.direction = [a * b for a, b in zip(
                child_limb_settings.direction, mirror_vector)]
            child_limb_settings.up_direction = [a * b for a, b in zip(
                child_limb_settings.up_direction, mirror_vector)]
            child_limb_settings.aim_vector = [
                -1 * _ for _ in child_limb_settings.aim_vector]
            child_limb_settings.up_vector = [
                -1 * _ for _ in child_limb_settings.up_vector]
            child_limb_settings.color = PymonkEnum.RED
            child_limb_settings.graph_offset = [a * b for a, b in zip(
                    child_limb_settings.graph_offset, mirror_vector)]
            child_limb_settings.graph_position = [a * b for a, b in zip(
                child_limb_settings.graph_position, mirror_vector)]
        child_pymel_limb = self.get_initialized_pymel_limb(
            child_limb_type, limb_settings=child_limb_settings)
        LOGGER.debug(f'child_pymel_limb: {child_pymel_limb}')
        # Make new_child_limb an actual child of limb
        if parent_pymel_limb:
            child_pymel_limb.setParent(parent_pymel_limb)

        # Place new child_pymel_limb at position
        self.set_pymel_limb_position(
            child_pymel_limb, parent_pymel_limb, position=position)
        return child_pymel_limb

    def add_structure_children_limbs(self, pymel_limb,
                                     children_structure_list, indent=0):
        """
        Recursively add children based on given children_structure_dict of
        child_limb_types.
        :param pymel_limb: PymelLimb instance to add children to
        :type pymel_limb: PymelLimb
        :param children_structure_list: dict describing each children
        limb_type as a key, and a list of dict for grand children
        {'child_type': [{'grand_child_type': []}]}
        :type children_structure_list: list
        :raise TypeError: if given children_structure_dict is not a dict
        :raise TypeError: if child_limb_type key of children_structure_dict is
        not a string
        :raise TypeError: if grand_children_dicts_list value of
        children_structure_dict is not a list
        """
        ind = Indent(indent)
        LOGGER.debug(f'{ind.nt()}pymel_limb: {children_structure_list}')
        LOGGER.debug(f'{ind.nt(1)}children_structure_list:'
                     f' {children_structure_list}')

        if not isinstance(children_structure_list, list):
            raise TypeError(
                f'Expected a children_structure_dict of type {list}, '
                f'got {type(children_structure_list)}.')

        for child_structure_dict in children_structure_list:
            for child_limb_type, grand_children_dicts_list in \
                    child_structure_dict.items():
                if not isinstance(child_limb_type, string_types):
                    raise TypeError(
                        f'Expected a child_limb_type of type {string_types}, '
                        f'got {type(child_limb_type)}.')

                if not isinstance(grand_children_dicts_list, list):
                    raise TypeError(
                        f'Expected a grand_children_dicts_list of type '
                        f'{list}, got {type(grand_children_dicts_list)}.')

                LOGGER.debug(f'{ind.nt(2)}Adding child_limb of type'
                             f' {child_limb_type} ...')
                child_pymel_limb = self.add_child_limb_of_type(
                    pymel_limb, child_limb_type)
                LOGGER.debug(f'{ind.nt(3)}child_pymel_limb: {child_pymel_limb}')
                self.add_structure_children_limbs(
                    child_pymel_limb, grand_children_dicts_list)

    def mirror_limb(
            self, child_limb, parent_pymel_limb, mirror_side,
            mirror_position, mirror_vector=None, indent=0):
        ind = Indent(indent)
        # get child's type
        limb_type = child_limb.otherType.get()

        # create a mirror child
        LOGGER.debug(f'{ind.nt(2)}Creating a mirror child...')
        mirror_child_limb = self.add_child_limb_of_type(
            parent_pymel_limb=parent_pymel_limb,
            child_limb_type=limb_type,
            position=mirror_position,
            side=mirror_side,
            mirror_vector=mirror_vector,
        )
        LOGGER.debug(f'{ind.nt(2)}mirror_child_limb: {mirror_child_limb}')

    @classmethod
    def get_mirror_side(cls, pymel_limb):
        side_name = pymel_limb.get_side_name()
        LOGGER.debug(f'side_name: {side_name}')
        LOGGER.debug('PymonkEnum.SIDES:')
        for i, _ in enumerate(PymonkEnum.SIDES):
            LOGGER.debug('- {}: {}'.format(i, _))
        try:
            index = PymonkEnum.SIDES.index(side_name)
        except ValueError as e:
            LOGGER.warning(f'{pymel_limb} is not sided and will be returned  '
                           f'has a mirror side')
            return side_name
        LOGGER.debug(f'index: {index}')
        mirror_index = 1 - index
        LOGGER.debug(f'mirror_index: {mirror_index}')
        return PymonkEnum.SIDES[mirror_index]

    @classmethod
    def get_mirror_pymel_limb(cls, pymel_limb):
        """
        Return a pymel_limb with the same type and increment as given
        pymel_limb, but opposite side. If given pymel limb is center sided,
        it will be simply returned.
        :param pymel_limb: pymel_limb to be mirrored
        :type pymel_limb: PymelLimb
        :return: mirror pymel limb
        :rtype: PymelLimb
        """
        limb_type = pymel_limb.otherType.get()
        mirror_side_name = cls.get_mirror_side(pymel_limb)
        limb_increment = pymel_limb.increment.get()

        LOGGER.debug('Getting mirror pymel limbs...')
        mirror_pymel_limbs = cls.get_pymel_limbs_of_type(
            limb_type, side=mirror_side_name, increment=limb_increment)
        LOGGER.debug(f'mirror_pymel_limbs: {mirror_pymel_limbs}')
        if not mirror_pymel_limbs:
            raise NoMirrorLimbError(
                'Could not find any mirror pymel_limb from {}'.format(
                    pymel_limb))
        if len(mirror_pymel_limbs) > 1:
            raise IndexError(f'Expected only 1 mirror pymel_limb, '
                             f'got {len(mirror_pymel_limbs)}')
        return mirror_pymel_limbs[0]

    @classmethod
    def get_mirror_parent(cls, pymel_limb):
        if pymel_limb.is_sided:
            return cls.get_mirror_pymel_limb(pymel_limb)
        else:
            return pymel_limb

    def apply_preset(self, asset_structure):
        """
        Apply an asset preset on self.root_pymel_limb
        :param asset_structure: instance of AssetStructure class
        :type asset_structure: AssetStructure
        """
        asset_structure_dict = asset_structure.dict
        root_asset_structure = asset_structure_dict.get('root')
        self.add_structure_children_limbs(self.root_pymel_limb,
                                          root_asset_structure)

    def create_asset_guides(self, pymel_limb):
        """
        Create the guides of the given pymel limb and the guides
        of all its children
        """
        self.build_limb_guides(pymel_limb)
        children_limbs = pymel_limb.get_children()
        for child_limb in children_limbs:
            self.create_asset_guides(child_limb)

    def mirror_asset_limbs(self, pymel_limb, mirror_vector=(-1, 1, 1),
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
        LOGGER.debug('mirroring pymel_limb: {} ...'.format(pymel_limb))
        # get mirror parent
        mirror_parent = self.get_mirror_parent(pymel_limb)
        LOGGER.debug('{}mirror_parent: {}'.format(ind.nt(1), mirror_parent))

        # get list of children
        children_limbs = pymel_limb.get_children()
        for child_limb in children_limbs:
            # get each child side
            child_side_name = child_limb.get_side_name()
            # if child is sided
            if child_side_name in PymonkEnum.SIDES:
                # get mirror side
                mirror_side = self.get_mirror_side(child_limb)
                LOGGER.debug('mirror_side: {}'.format(mirror_side))

                # get mirror position
                mirror_position = get_mirror_position(
                    item=child_limb, parent=mirror_parent,
                    mirror_vector=mirror_vector)
                LOGGER.debug('{}mirror_position: {}'.format(ind.nt(2),
                             mirror_position))

                # try to get the mirror child limb
                try:
                    mirror_child_limb = self.get_mirror_pymel_limb(child_limb)
                    self.set_pymel_limb_position(
                        mirror_child_limb, pymel_limb, position=mirror_position)
                except NoMirrorLimbError as e:
                    # mirror child limb does not exist yet
                    LOGGER.debug('{}, adding a new one...'.format(str(e)))
                    self.mirror_limb(child_limb,
                                     mirror_parent,
                                     mirror_side=mirror_side,
                                     mirror_position=mirror_position,
                                     mirror_vector=mirror_vector)

            self.mirror_asset_limbs(child_limb)

    def mirror_asset_guides(self, pymel_limb, mirror_vector=(-1, 1, 1)):
        self.mirror_limb_guides(pymel_limb, mirror_vector=mirror_vector)
        children_limbs = pymel_limb.get_children()
        for child_limb in children_limbs:
            # get each child side
            child_side_name = child_limb.get_side_name()
            # if child is sided
            if child_side_name in PymonkEnum.SIDES:
                # get mirror side
                mirror_side = self.get_mirror_side(child_limb)
                LOGGER.debug('mirror_side: {}'.format(mirror_side))

            self.mirror_asset_guides(child_limb)
        message = 'Mirror asset guides complete'
        return message

    def mirror_limb_guides(self, pymel_limb, mirror_vector=(-1, 1, 1)):
        """
        Get the mirror_pymel_limb from given pymel_limb and mirror the
        guide's position
        :param pymel_limb:
        :type pymel_limb:
        :param mirror_vector: optional mirror 3d vector, default is -x
        :type mirror_vector: tuple, list
        :return:
        :rtype:
        """
        source_guides = pymel_limb.get_guides()
        mirror_pymel_limb = self.get_mirror_pymel_limb(pymel_limb)
        destination_guides = mirror_pymel_limb.get_guides()
        for source_guide, destination_guide in zip(source_guides,
                                                   destination_guides):
            LOGGER.debug('source_guide: {}'.format(source_guide))
            LOGGER.debug('destination_guide: {}'.format(destination_guide))
            source_position = pm.xform(source_guide, q=True, ws=True, t=True)
            pm.xform(destination_guide, ws=True, t=[a * b for a, b in zip(
                source_position, mirror_vector)])
        message = 'Mirror limb guides complete'
        return message

    def get_depth_asset_depth(self):
        """
        Get an asset depth by running recursive method get_depth starting from
        root_pymel_limb
        """
        return self.get_depth(self.root_pymel_limb)

    def create_asset_rig(self, pymel_limb):
        """
        Recursive function that loops onto itself to ask every limb and all
        of their children to create their own rig
        :param pymel_limb: pymel limb to start building rig from
        :type pymel_limb: PymelLimb
        """
        self.build_limb_rig(pymel_limb)
        children_limbs = pymel_limb.get_children()
        for child_limb in children_limbs:
            self.create_asset_rig(child_limb)

    def create_asset_mod(self, pymel_limb):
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
            self.create_asset_mod(child_limb)
        message = 'Create asset mod complete'
        return message

    def create_full_asset_rig(self, pymel_limb):
        """
        Start recursively building limb rig from given pymel_limb,
        propagating to all children and then creates skin and anim selections
        sets
        :param pymel_limb:
        :type pymel_limb: PymelLimb
        """
        self.mirror_asset_limbs(pymel_limb)
        self.create_asset_rig(pymel_limb)
        # create_character_sets('skin')
        # create_character_sets('anim')
        message = 'Create asset rig complete'
        return message

    def delete_asset_guides(self, pymel_limb):
        """
        Delete the guides of the given pymel limb and the guides
        of all its children
        """
        children_limbs = pymel_limb.get_children()
        for child_limb in children_limbs:
            self.delete_asset_guides(child_limb)
        try:
            self.delete_limb_guides(pymel_limb)
        except MissingGuidesError as e:
            LOGGER.warning(str(e))
        message = 'Delete asset guides complete'
        return message

    def delete_asset_rig(self, pymel_limb):
        """
        Delete the guides of the given pymel limb and the guides
        of all its children
        """
        children_limbs = pymel_limb.get_children()
        for child_limb in children_limbs:
            self.delete_asset_rig(child_limb)
        self.delete_limb_rig(pymel_limb)
        message = 'Delete asset rig complete'
        return message
