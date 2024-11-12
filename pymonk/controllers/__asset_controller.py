from six import string_types

from collections import OrderedDict

from smks_core.logging import LOGGER, Indent
from smks_core.maya.naming_conventions.constants import \
    DEFAULT_NAMING_CONVENTION_NAME

# from smks_core.pymonk.controllers.__asset_properties import AssetProperties
from smks_core.pymonk.assets.maya.limbs.maya_limb import MayaLimb
from smks_core.pymonk.assets.maya.limbs.models.maya_limb_model import \
    MayaLimbModel
from smks_core.pymonk.assets.maya.limbs.settings.limb_settings_registry import \
    LimbSettingsRegistry
from smks_core.pymonk.enums.pymonk_enum import PymonkEnum

from smks_core.pymonk.exceptions import NoMirrorLimbError


class AssetController(object):
    """
    TODO - DEPRECATED
    Methods to build and edit Pymonk Asset structures:
    - get_initialized_pymel_limb
    - mirror_asset_limbs
    - apply_preset
    - create_asset_rig
    """

    def __init__(self):
        super().__init__()
        raise DeprecationWarning('Please remove')

    def get_initialized_pymel_limb(
            self, limb_type: str, limb_settings: LimbSettingsRegistry=None,
            pymel_limb: MayaLimbModel=None,
            asset_name: str=None,
            naming_convention_name: str=DEFAULT_NAMING_CONVENTION_NAME)\
            -> MayaLimb:
        """
        Get a limbs instance of the required limb_type
        Args:
            limb_type: required limbs type
            limb_settings: required limbs settings
            pymel_limb: pymel_limbs instance (optional)
            asset_name: asset_name, for Root limbs only (optional)
            naming_convention_name: NamingConvention name

        Returns:
            Limb instance
        Raises:
            TypeError: if limb_type argument is not a string

        """
        if pymel_limb is None:
            global_index = self._get_next_global_index()
            if limb_settings is None:
                limb_settings = LimbSettingsRegistry.get_limb_settings(limb_type)
            # Get a new pymel_limbs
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
        return self.recursive_get_depth(self.root_limb_model)

    @classmethod
    def get_default_pymel_limb_local_position(cls, child_pymel_limb,
                                              parent_pymel_limb):
        """
        Get default pymel_limbs local position calculated from child_offset +
        parent_length * parent_direction
        :param child_pymel_limb: child PymelLimb to place
        :type child_pymel_limb: PymelLimb
        :param parent_pymel_limb: parent PymelLimb to calculate position from
        :type parent_pymel_limb: PymelLimb
        :return: 3D vector for default limbs position
        :rtype: list
        """
        child_pymel_limb_type = child_pymel_limb.otherType.get()
        child_limb_settings = cls.get_limb_settings(child_pymel_limb_type)
        # Place new child_pymel_limb
        offset = child_limb_settings.offset
        # get parent settings from pymel_limbs
        if parent_pymel_limb:
            LOGGER.debug(f'parent_pymel_limb: {parent_pymel_limb}')
            parent_limb_settings = LimbSettingsRegistry.get_from_limb_model(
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
        Get the opposite side from given pymel_limbs's.
        :param pymel_limb: PymelLimb to mirror side of.
        :type pymel_limb: PymelLimb
        :return: opposite side name
        :rtype: str
        """
        side_name = pymel_limb.get_side_name()
        LOGGER.debug(f'side_name: {side_name}')
        LOGGER.debug('PymonkEnum.SIDES:')
        for i, _ in enumerate(PymonkEnum.MIRROR_SIDES):
            LOGGER.debug('- {}: {}'.format(i, _))
        try:
            index = PymonkEnum.MIRROR_SIDES.index(side_name)
        except ValueError as e:
            LOGGER.error(str(e))
            LOGGER.warning(f'{pymel_limb} is not sided and will be returned  '
                           f'has a mirror side')
            return side_name
        LOGGER.debug(f'index: {index}')
        mirror_index = 1 - index
        LOGGER.debug(f'mirror_index: {mirror_index}')
        return PymonkEnum.MIRROR_SIDES[mirror_index]

    @classmethod
    def get_mirror_pymel_limb(cls, pymel_limb, ignore_increment=False):
        """
        Return a pymel_limbs with the same type and increment as given
        pymel_limbs, but opposite side. If given pymel limbs is center sided,
        it will be simply returned.
        :param pymel_limb: pymel_limbs to be mirrored
        :type pymel_limb: PymelLimb
        :param ignore_increment: True if increment should matched of False.
        :type ignore_increment: bool
        :return: mirror pymel limbs
        :rtype: PymelLimb
        :raises
            NoMirrorLimbError: if no mirror PymelLimb could be found.
            IndexError: if more than 1 mirror PymelLimb has been found.
        """
        limb_type = pymel_limb.otherType.get()
        mirror_side_name = cls.get_mirror_side(pymel_limb)
        limb_increment = pymel_limb.increment.get()
        if ignore_increment:
            mirror_pymel_limbs = cls.get_pymel_limbs_of_type(
                limb_type, side=mirror_side_name, increment=None)
        else:
            mirror_pymel_limbs = cls.get_pymel_limbs_of_type(
                limb_type, side=mirror_side_name, increment=limb_increment)
        if not mirror_pymel_limbs:
            raise NoMirrorLimbError(f'Could not find any mirror pymel_limbs '
                                    f'from {pymel_limb}.')
        if len(mirror_pymel_limbs) > 1:
            raise IndexError(f'Expected only 1 mirror pymel_limbs, got '
                             f'{len(mirror_pymel_limbs)}')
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
        LOGGER.warning('DEPRECATED - Please use MayaLimb.get_mirror_parent() '
                       'method instead.')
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

    def add_child_limb_of_type(self, parent_pymel_limb, child_limb_settings,
                               position=None):
        """
        TODO - Remove (DEPRECATED)
        Create a new child_pymel_limb and parent it as a child of given limbs
        Args:
            parent_pymel_limb: PymelLimb instance to be the parent of the new
            child_limb.
            child_limb_settings: BaseLimb instance
            position: optional 3D vector position for new PymelLimb

        Returns:
            Limb instance
        """
        LOGGER.warning('DEPRECATED - Please use MayaAsset.add_child_limb('
                       'limb, child_limb_settings) method instead.')
        raise DeprecationWarning('DEPRECATED - Please use MayaAsset.add_child_limb('
                       'limb, child_limb_settings) method instead.')
        child_pymel_limb = self.get_initialized_pymel_limb(
            limb_type=child_limb_settings.get_build_type(),
            limb_settings=child_limb_settings)
        if parent_pymel_limb:
            child_pymel_limb.setParent(parent_pymel_limb)
        self.set_pymel_limb_position(
            child_pymel_limb, parent_pymel_limb, position=position)
        return child_pymel_limb

    @staticmethod
    def _check_dict_data(child_limb_type, child_side,
                         grand_children_dicts_list):
        """
        Check given child_limb_type and grand_children_dicts_list types.
        :param child_limb_type: limbs type name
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
        :raises
            TypeError: if grand_children_dicts_list value of
            children_structure_dict is not a list
        """
        LOGGER.warning('DEPRECATED - please use Asset.add_structure_children_limbs method instead')
        ind = Indent(indent)

        if not isinstance(pymel_dict, (dict, OrderedDict)):
            raise TypeError(f'Expected {(dict, OrderedDict)}, got'
                            f' {type(pymel_dict)}.')
        LOGGER.debug(f'{ind.nt(1)}pymel_dict: {pymel_dict}')

        children_limbs_list = pymel_dict.get('children')
        LOGGER.debug(f'{ind.nt(1)}children_limbs_list: {children_limbs_list}')

        side = pymel_dict.get('side')
        LOGGER.debug(f'{ind.nt()}side: {side}')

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

    # def apply_preset(self, asset_structure_dict: dict):
    #     """
    #     DEPRECATED - please use MayaAsset.apply_preset method fron now on.
    #     Apply an asset preset on self.root_limb_model
    #     :param asset_structure_dict: asset structure models
    #     :type asset_structure_dict: dict
    #     :raises
    #         MissingRootError: if self.root_pymel_limb is False
    #     """
    #     raise DeprecationWarning('DEPRECATED - please use '
    #                            'MayaAsset.apply_preset method from now on.')
    #     # if not self.root_limb_model:
    #     #     raise MissingRootError('Cannot import an asset structure. Please '
    #     #                            'create an asset root first.')
    #     # root_asset_structure = asset_structure_dict.get('root')
    #     # self.recursive_add_structure_children_limbs(self.root_limb_model,
    #     #                                             root_asset_structure)

    def add_child_mirror_limb_from_pymel_limb(self, child_limb,
                                              parent_pymel_limb, mirror_side,
                                              mirror_position):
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
        """
        child_limb_type = child_limb.otherType.get()
        child_limb_settings = self.get_limb_settings(child_limb_type)
        # child_limb_settings.set_side(mirror_side)
        child_limb_settings.set_side(mirror_side)
        mirror_child_limb = self.add_child_limb_of_type(
            parent_pymel_limb=parent_pymel_limb,
            child_limb_settings=child_limb_settings,
            position=mirror_position)
        return mirror_child_limb
