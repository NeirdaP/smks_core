from six import string_types

import pymel.core as pm

from smks_core.utils.maya import pymel_tools
from smks_core.logging import LOGGER, Indent
from smks_core.naming_conventions import DEFAULT_NAMING_CONVENTION_NAME
from smks_core.naming_conventions import get_convention

from smks_core.rigging.pymonk.maya_limb.pymel_limb import PymelLimb
from smks_core.rigging.pymonk.pymonk_enum import PymonkEnum
# from smks_core.rigging.pymonk.limb_settings import LIMB_TYPE_NAMES
# from smks_core.rigging.pymonk.limb_settings import LIMB_CLASSES
from smks_core.rigging.pymonk.limb_settings import LimbSettings

from .pymel_limb_exceptions import ExistingRootError
from .pymel_limb_exceptions import MultipleRootsError
# from .rig import RigBuilder
# from .guide import ExistingGuidesError

from .builder.guide import GuideBuilder
from .builder.rig import RigBuilder
from .pymel_limb_attributes import AttributesEnum


class PymelLimbController(object):
    """
    Holds every attribute, method and property relative to dealing with
    PymelLimbs
    """
    # limb_types = tuple(LIMB_TYPE_NAMES)

    def __init__(self):
        super(PymelLimbController, self).__init__()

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

    @property
    def limb_graph_info_attributes(self):
        """
        Return a list of attributes that should be displayed aside from the
        graph view
        :return: list of attribute names
        :rtype: list
        """
        return PymelLimb.GRAPH_INFO

    @staticmethod
    def check_pymel_limb(item):
        """
        Raise a TypeError if given item is not a PymelLimb instance
        :param item: any item
        :type item: any type
        :raise TypeError: if given item is not a PymelLimb instance
        """
        if not isinstance(item, PymelLimb):
            raise TypeError('Expected PymelLimb instance, got {}'.format(
                type(item)))

    def get_pymel_limb(
            self, core_name, side=None, limb_settings=None,
            naming_convention_name=DEFAULT_NAMING_CONVENTION_NAME):
        """
        Return a LimbLoc from a given name, whether it exists or not. If it
        exists, return an instance of the LimbLoc PymelNode, and if not, create
        one and return it.
        :param core_name: Core Name of the desired LimbLoc
        :type core_name: str
        :param side: Side Name of the desired LimbLoc
        :type side: str
        :param limb_settings: Limb settings instance
        :type limb_settings: BaseLimb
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

        LOGGER.info('Getting PymelLimb instance from name {} ...'.format(
            pymel_limb_name))
        if core_name == PymonkEnum.ROOT and self.root_pymel_limb:
            raise ExistingRootError('Only one single Asset Root can exist '
                                    'in a scene.')
        pymel_limb = pymel_tools.get_virtual_instance_from_name(
            pymel_limb_name, PymelLimb)
        LOGGER.info('pymel_limb: {}'.format(pymel_limb))

        pymel_limb.initialize(limb_settings)

        return pymel_limb

    @staticmethod
    def get_pymel_limbs():
        """
        List all existing instances of PymelLimb in the scene.
        :return: All instances of PymelLimb in the scene.
        :rtype: list
        """
        return pymel_tools.list_virtual_instances(PymelLimb)

    @classmethod
    def get_pymel_limbs_of_type(cls, limb_type):
        """
        Return a list of PymelLimb instances with the given limb_type
        :param limb_type: limb_type
        :type limb_type: str, unicode
        :return: list of PymelLimb instances
        :rtype: list
        """
        pymel_limbs_of_type = []
        for pymel_limb in cls.get_pymel_limbs():
            if pymel_limb.otherType.get() == limb_type:
                pymel_limbs_of_type.append(pymel_limb)
        return pymel_limbs_of_type

    @classmethod
    def get_pymel_limb_from_name(cls, name):
        """
        Return a pymel_limb instance that has the given name
        :param name: name that the sought pymel_limb should have
        :type name: str
        :return: PymelLimb instance with given name
        :rtype: PymelLimb
        """
        pymel_limbs = cls.get_pymel_limbs()
        for pymel_limb in pymel_limbs:
            if pymel_limb.name() == name:
                return pymel_limb

    @classmethod
    def get_selected_pymel_limbs(cls):
        """
        Return a list of selected pymel_limbs
        :return: selected pymel_limbs
        :rtype: list
        """
        pymel_limbs = cls.get_pymel_limbs()
        return pm.ls(pymel_limbs, sl=True)

    @classmethod
    def get_selected_pymel_limbs_of_type(cls, limb_type):
        """
        Return a list of selected pymel_limbs
        :return: selected pymel_limbs
        :rtype: list
        """
        type_specific_pymel_limbs = cls.get_pymel_limbs_of_type(limb_type)
        return pm.ls(type_specific_pymel_limbs, sl=True)

    @classmethod
    def get_limb_name(cls, limb_loc):
        # cls.check_pymel_limb(limb_loc)
        return limb_loc.nodeName().capitalize()

    @staticmethod
    def _get_limb_settings(limb_type, asset_name=None):
        """
        :param limb_type: limb_type name string
        :type limb_type: str
        :param asset_name: asset_name string
        :type asset_name: str
        :return: BaseLimb instance, based on given limb_type name
        :rtype: BaseLimb
        """
        limb_class = LimbSettings.get_from_name(limb_type)
        LOGGER.info('limb_class: {}'.format(limb_class))
        if limb_class is None:
            raise TypeError('Expected a valid limb_type string ({}), '
                            'got {}'.format(LimbSettings.get_names(), limb_type))

        if limb_type == PymonkEnum.ROOT:
            limb_settings = limb_class(asset_name)
        else:
            limb_settings = limb_class()
        LOGGER.info('limb_settings: {}'.format(limb_settings))
        return limb_settings

    def _get_limb_settings_from_pymel_limb(self, pymel_limb):
        """
        :param pymel_limb: instance of PymelLimb
        :type pymel_limb: PymelLimb
        :return: BaseLimb instance, based on given PymelLimb's limb type
        :rtype: BaseLimb
        """
        limb_type = pymel_limb.otherType.get()
        if hasattr(pymel_limb, PymonkEnum.ASSET_NAME):
            asset_name = pymel_limb.asset_name.get()
        else:
            asset_name = None
        return self._get_limb_settings(limb_type, asset_name)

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
            limb_settings = self._get_limb_settings(
                limb_type, asset_name=asset_name)

            # Get a new pymel_limb
            pymel_limb = self.get_pymel_limb(
                core_name=limb_type,
                side=limb_side,
                limb_settings=limb_settings,
                naming_convention_name=naming_convention_name)
        else:
            raise ValueError('Returning None')
        return pymel_limb

    @staticmethod
    def set_limb_graph_position(limb_loc, graph_position):
        """
        Set the limb_loc.graph_position attribute to given x,y coordinates
        :param limb_loc:
        :type limb_loc:
        :param graph_position:
        :type graph_position:
        """
        LOGGER.info('Setting graph_position {} to limb_loc {}...'.format(
            graph_position, limb_loc))
        limb_loc.graph_position.set(graph_position)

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
        parent_limb_settings = self._get_limb_settings_from_pymel_limb(
            pymel_limb)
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
        LOGGER.info('{}pymel_limb: {}'.format(ind.nt(),
                                              children_structure_list))
        LOGGER.info('{}children_structure_list: {}'.format(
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

                LOGGER.info('{}Adding child_limb of type {} ...'.format(
                    ind.nt(2), child_limb_type))
                child_pymel_limb = self.add_child_limb_of_type(
                    pymel_limb, child_limb_type)
                LOGGER.info('{}child_pymel_limb: {}'.format(ind.nt(3),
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

    @staticmethod
    def create_limb_guides(pymel_limb):
        """
        Create given pymel_limb's guides
        :param pymel_limb: PymelLimb instance
        :type pymel_limb: PymelLimb
        """
        # Create an instance of GuideBuilder
        guide_builder = GuideBuilder(pymel_limb)

        # Ask the guide_builder to create the guides
        guide_builder.create()

    @staticmethod
    def create_limb_rig(pymel_limb):
        # Create an instance of GuideBuilder
        rig_builder = RigBuilder(pymel_limb)

        # Ask the guide_builder to create the guides
        rig_builder.create()

    def create_asset_guides(self, pymel_limb):
        """
        Create the guides of the given pymel limb and the guides
        of all its children
        """
        self.create_limb_guides(pymel_limb)
        children_limbs = pm.listRelatives(pymel_limb)
        for child_limb in children_limbs:
            self.create_asset_guides(child_limb)

    def create_asset_rig(self, pymel_limb):
        # if not pymel_limb.root == pymel_limb:
        self.create_limb_rig(pymel_limb)
        children_limbs = pm.listRelatives(pymel_limb)
        for child_limb in children_limbs:
            self.create_asset_rig(child_limb)

    @staticmethod
    def select_limb_in_outliner(pymel_limbs):
        """
        Select given pymel_limb in Maya Scene
        :param pymel_limbs: list of pymel_limbs
        :type pymel_limbs: list
        """
        pm.select(pymel_limbs, replace=True)

    @staticmethod
    def delete_nodes(pymel_limb, node_type):
        """
        delete all the nodes of a certain category linked to this pymel_limb
        :param node_type: string
        """
        nodes = pymel_limb.get_pymel_limb_connections(node_type)
        if not nodes:
            raise AttributeError('No node seem to be connected to {}.{}'.format(
                pymel_limb, node_type))
        for node in nodes:
            try:
                pm.delete(node)
            except Exception as e:
                raise e

    @staticmethod
    def delete_limb_guides(pymel_limb):
        """
        Delete all the guide elements of the given pymel limb and reset all its
        guides attributes
        """
        for guide in pymel_limb.get_guides():
            pm.delete(guide)
        pymel_limb.reset_multi_attr(AttributesEnum.GUIDES)

        for guide_sys_node in pymel_limb.get_guide_system_nodes():
            pm.delete(guide_sys_node)
        pymel_limb.reset_multi_attr(AttributesEnum.GUIDE_SYSTEM_NODES)

        if hasattr(pymel_limb, AttributesEnum.GUIDE_GRP):
            guide_grp = pymel_limb.get_guide_grp()
            LOGGER.info('Deleting guide_grp: {}'.format(guide_grp))
            pm.delete(guide_grp)
            pymel_limb.reset_multi_attr(AttributesEnum.GUIDE_GRP)

    @staticmethod
    def delete_limb_rig(pymel_limb):
        if pymel_limb.get_skin_joints():
            pm.delete(pymel_limb.get_skin_joints()[0])
        pymel_limb.reset_multi_attr(AttributesEnum.SKIN_JOINTS)

        if pymel_limb.get_controllers():
            pm.delete(pymel_limb.get_controllers()[0])
        pymel_limb.reset_multi_attr(AttributesEnum.CONTROLLERS)

        for system_node in pymel_limb.get_system_nodes():
            pm.delete(system_node)
        pymel_limb.reset_multi_attr(AttributesEnum.SYSTEM_NODES)

    def delete_guide_hierachy(self, pymel_limb):
        """
        Delete the guides of the given pymel limb and the guides
        of all its children
        """
        children_limbs = pm.listRelatives(pymel_limb)
        for child_limb in children_limbs:
            self.delete_limb_guides(child_limb)
        self.delete_limb_guides(pymel_limb)

    def delete_rig_hierachy(self, pymel_limb):
        """
        Delete the guides of the given pymel limb and the guides
        of all its children
        """
        children_limbs = pm.listRelatives(pymel_limb)
        for child_limb in children_limbs:
            self.delete_rig_hierachy(child_limb)
        self.delete_limb_rig(pymel_limb)

    @staticmethod
    def delete_limb(pymel_limb):
        """
        Delete given pymel limb
        :param pymel_limb:
        :type pymel_limb:
        """
        LOGGER.info('pymel_limb: {}'.format(pymel_limb))
        pm.select(clear=True)
        pm.delete(pymel_limb)
