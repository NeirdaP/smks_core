from six import string_types

import pymel.core as pm

from smks_core.logging import LOGGER, Indent
from smks_core.naming_conventions import DEFAULT_NAMING_CONVENTION_NAME
from smks_core.naming_conventions import get_convention

from smks_core.rigging.pymonk.pymonk_enum import PymonkEnum
from smks_core.rigging.pymonk.maya_limb.pymel_limb_controller import \
    PymelLimbController
from smks_core.rigging.pymonk.maya_limb.pymel_limb_exceptions import \
    MultipleRootsError
from smks_core.rigging.pymonk.maya_limb.pymel_limb_exceptions import \
    ExistingRootError
from smks_core.rigging.pymonk.limb_settings import LimbSettings


class AssetController(PymelLimbController):
    def __init__(self):
        super(AssetController, self).__init__()

    @property
    def root_pymel_limb(self):
        """
        List all existing PymelLimb instances of type PymonkEnum.ROOT
        in the Maya scene and return the first one.
        :return: PymelLimb instance if a root_limb exists or None
        :rtype: PymelLimb, None
        """
        root_pymel_limbs = self.get_pymel_limbs_of_type(PymonkEnum.ROOT)
        LOGGER.info('root_pymel_limbs: {}'.format(root_pymel_limbs))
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
        root_pymel_limb = self.root_pymel_limb
        if root_pymel_limb is None:
            return None
        LOGGER.info('root_loc: {}'.format(root_pymel_limb))
        asset_name = root_pymel_limb.asset_name.get()
        LOGGER.info('existing_asset_name: {}'.format(asset_name))
        LOGGER.info('Returning asset_name {} from pymel_limb: {}.'.format(
            asset_name, root_pymel_limb))
        return asset_name

    @asset_name.setter
    def asset_name(self, asset_name):
        self.root_pymel_limb.asset_name.set(asset_name)

    @staticmethod
    def _get_limb_settings(limb_type):
        """
        :param limb_type: limb_type name string
        :type limb_type: str
        :return: BaseLimb instance, based on given limb_type name
        :rtype: BaseLimb
        """
        limb_settings = LimbSettings.get_from_name(limb_type)
        LOGGER.info('limb_settings: {}'.format(limb_settings))
        if limb_settings is None:
            raise TypeError(
                'Expected a valid limb_type string ({}), got {}'.format(
                    LimbSettings.get_names(), limb_type))

        LOGGER.info('limb_settings: {}'.format(limb_settings))
        return limb_settings

    def get_pymel_limb(
            self, core_name, side=None, global_index=None, limb_settings=None,
            asset_name=asset_name,
            naming_convention_name=DEFAULT_NAMING_CONVENTION_NAME):
        """
        Return a LimbLoc from a given name, whether it exists or not. If it
        exists, return an instance of the LimbLoc PymelNode, and if not, create
        one and return it.
        :param core_name: Core Name of the desired LimbLoc
        :type core_name: str
        :param side: Side Name of the desired LimbLoc
        :type side: str
        :param global_index: Global Index of pymel_limb
        :type global_index: int
        :param limb_settings: Limb settings instance
        :type limb_settings: BaseLimb
        :param asset_name: Asset Name of the desired PymelLimb (strictly for
        root limbs)
        :type asset_name: str
        :param naming_convention_name: Name of the desired Naming Convention
        :type naming_convention_name: str
        :return: new or already existing LimbLoc Pymel instance
        :rtype: PymelLimb
        """
        LOGGER.info('Getting pymel_limb...')
        LOGGER.info('core_name: {}'.format(core_name))
        LOGGER.info('side: {} ({})'.format(side, type(side)))

        naming_convention = get_convention(naming_convention_name)
        LOGGER.info('naming_convention: {}'.format(naming_convention))

        # Build pymel_limb name
        pymel_limb_name = naming_convention.get_name(
            core_name, 'limb', side=side, extra_part='')

        LOGGER.info(
            'Getting PymelLimb instance from pymel_limb_name {} ...'.format(
                pymel_limb_name))

        # Check of required pymel_limb is of type root and if no other root
        # exists.
        if core_name == PymonkEnum.ROOT and self.root_pymel_limb:
            raise ExistingRootError('Only one single Asset Root can exist '
                                    'in a scene.')

        pymel_limb = self.get_new_or_existing_pymel_limb(pymel_limb_name)
        LOGGER.info('pymel_limb: {}'.format(pymel_limb))

        pymel_limb.initialize(limb_settings, global_index,
                              asset_name=asset_name)

        return pymel_limb

    @classmethod
    def return_higher_index(cls, limb, higher_index, indent=0):
        ind = Indent(indent)
        global_index = limb.global_index.get()
        LOGGER.info('{}limb: {} (index: {})'.format(
            ind.nt(), limb, global_index))
        if global_index > higher_index:
            higher_index = global_index
        for child in limb.get_children():
            higher_index = cls.return_higher_index(
                child, higher_index, indent=indent+1)
        return higher_index

    def _get_max_global_index(self):
        root_limb = self.root_pymel_limb
        if root_limb:
            max_global_index = self.return_higher_index(root_limb, 0)
            LOGGER.info('returning max_global_index {}'.format(
                max_global_index))
            return max_global_index
        else:
            return 0

    def _get_next_global_index(self):
        if self.root_pymel_limb:
            min_global_index = len(self.root_pymel_limb.get_children(ad=True))
            max_global_index = self._get_max_global_index()
            LOGGER.info('max_global_index: {}'.format(max_global_index))
            if max_global_index < min_global_index:
                raise IndexError(
                    'Expected a minimum global index of {}, got {}'.format(
                        min_global_index, max_global_index))
            next_global_index = max_global_index + 1
            LOGGER.info('next_global_index: {}'.format(next_global_index))
            return next_global_index
        else:
            return 0

    def get_initialized_pymel_limb(
            self, limb_type, limb_side=None, pymel_limb=None, asset_name=None,
            naming_convention_name=DEFAULT_NAMING_CONVENTION_NAME):
        """
        Get a limb instance of the required limb_type
        :param limb_type: required limb type
        :type limb_type: str
        :param limb_side: required limb side
        :type limb_side: str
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
        LOGGER.info('naming_convention_name: {}'.format(naming_convention_name))

        if pymel_limb is None:
            limb_settings = self._get_limb_settings(limb_type)

            global_index = self._get_next_global_index()
            # new_limb_increment = rename_limbs_of_type(limb_type)

            # Get a new pymel_limb
            pymel_limb = self.get_pymel_limb(
                global_index=global_index,
                core_name=limb_type,
                side=limb_side,
                limb_settings=limb_settings,
                asset_name=asset_name,
                naming_convention_name=naming_convention_name)
        else:
            raise ValueError('Returning None')
        return pymel_limb

    def add_child_limb_of_type(self, pymel_limb, child_limb_type, indent=0):
        """
        Create a new child_pymel_limb and parent it as a child of given limb
        :param pymel_limb: PymelLimb instance to be parent of the new child_limb
        :type pymel_limb: PymelLimb
        :param child_limb_type: limb type name
        :type child_limb_type: str
        """
        ind = Indent(indent)
        # Check that given limb is a PymelLimb instance
        # self.check_pymel_limb(pymel_limb)
        limb_settings = self._get_limb_settings(child_limb_type)
        child_pymel_limb = self.get_initialized_pymel_limb(child_limb_type)
        LOGGER.info('child_pymel_limb: {}'.format(child_pymel_limb))

        # Make new_child_limb an actual child of limb
        child_pymel_limb.setParent(pymel_limb)

        # Place new child_pymel_limb
        offset = limb_settings.offset
        direction = limb_settings.offset
        length = limb_settings.offset

        # get parent limb_settings from pymel_limb
        parent_limb_settings = LimbSettings.get_from_pymel_limb(pymel_limb)
        parent_length = parent_limb_settings.length
        parent_direction = parent_limb_settings.direction

        # get new child_pymel_limb position
        LOGGER.info('computing {} position:'.format(child_pymel_limb))
        LOGGER.info('{}offset: {}'.format(ind.nt(1), offset))
        LOGGER.info('{}parent_direction: {}'.format(ind.nt(1),
                                                    parent_direction))
        LOGGER.info('{}parent_length: {}'.format(ind.nt(1), parent_length))
        position = []
        for o, pd in zip(offset, parent_direction):
            position.append(o + parent_length * pd)
        LOGGER.info('{}position: {}'.format(ind.nt(2), position))

        # Place new child_pymel_limb as position
        LOGGER.info('Placing new child_pymel_limb {} at {}'.format(
            child_pymel_limb, position))
        pm.xform(child_pymel_limb, ws=False, t=position)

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
        LOGGER.debug('{}pymel_limb: {}'.format(ind.nt(),
                                              children_structure_list))
        LOGGER.debug('{}children_structure_list: {}'.format(
            ind.nt(1), children_structure_list))

        if not isinstance(children_structure_list, list):
            raise TypeError(
                'Expected a children_structure_dict of type {}, got {}.'
                .format(list, type(children_structure_list)))

        for child_structure_dict in children_structure_list:
            for child_limb_type, grand_children_dicts_list in \
                    child_structure_dict.items():
                if not isinstance(child_limb_type, string_types):
                    raise TypeError(
                        'Expected a child_limb_type of type {}, got {}.'.format(
                            string_types, type(child_limb_type)))

                if not isinstance(grand_children_dicts_list, list):
                    raise TypeError(
                        'Expected a grand_children_dicts_list of type {}, got '
                        '{}.'.format(list, type(grand_children_dicts_list)))

                LOGGER.debug('{}Adding child_limb of type {} ...'.format(
                    ind.nt(2), child_limb_type))
                child_pymel_limb = self.add_child_limb_of_type(
                    pymel_limb, child_limb_type)
                LOGGER.debug('{}child_pymel_limb: {}'.format(ind.nt(3),
                                                            child_pymel_limb))
                self.add_structure_children_limbs(
                    child_pymel_limb, grand_children_dicts_list)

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
        self.create_limb_guides(pymel_limb)
        children_limbs = pymel_limb.get_children()
        for child_limb in children_limbs:
            self.create_asset_guides(child_limb)

    def create_asset_rig(self, pymel_limb):
        # if not pymel_limb.root == pymel_limb:
        self.create_limb_rig(pymel_limb)
        children_limbs = pymel_limb.get_children()
        for child_limb in children_limbs:
            self.create_asset_rig(child_limb)

    def delete_asset_guides(self, pymel_limb):
        """
        Delete the guides of the given pymel limb and the guides
        of all its children
        """
        children_limbs = pymel_limb.get_children()
        for child_limb in children_limbs:
            self.delete_limb_guides(child_limb)
        self.delete_limb_guides(pymel_limb)

    def delete_asset_rig(self, pymel_limb):
        """
        Delete the guides of the given pymel limb and the guides
        of all its children
        """
        children_limbs = pymel_limb.get_children()
        for child_limb in children_limbs:
            self.delete_asset_rig(child_limb)
        self.delete_limb_rig(pymel_limb)
