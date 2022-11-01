import pymel.core as pm
from smks_core.logging import LOGGER
from smks_core.utils.maya import pymel_tools
# from smks_core.rigging.pymonk.limbs import LIMB_TYPE_NAMES
from smks_core.rigging.pymonk.limbs.maya_limb.pymel_limb import PymelLimb
from smks_core.naming_conventions import DEFAULT_NAMING_CONVENTION_NAME
from smks_core.naming_conventions import get_convention
from smks_core.rigging.pymonk.pymonk_enum import PymonkEnum
from .pymel_limb_exceptions import ExistingRootError
from .pymel_limb_exceptions import MultipleRootsError
# from .guide import GuideBuilder
# from .rig import RigBuilder
# from .guide import ExistingGuidesError


class PymelLimbController(object):
    """
    Holds every attribute, method and property relative to dealing with
    PymelLimbs
    """

    def __init__(self):
        super(PymelLimbController, self).__init__()

    # @property
    # def selected_char_instance(self):
    #     return self.model.get_char_instance(self.selected_char_name)

    # @property
    # def selected_root_loc(self):
    #     return self.model.selected_root_loc(self.selected_char_name)

    # @property
    # def model(self):
    #     return self._model

    # @staticmethod
    # def _get_name_from_convention(
    #         naming_convention, core_name, item_type, side=None):
    #     LOGGER.debug('naming_convention: {} ({})'.format(
    #         naming_convention, type(naming_convention)))
    #     if not naming_convention:
    #         raise NameError('Expected a naming convention, got: {}'.format(
    #             naming_convention))
    #     LOGGER.debug('naming_convention.get_name: {}'.format(
    #         naming_convention.get_name))
    #     LOGGER.debug('core_name: {}'.format(core_name))
    #     LOGGER.debug('item_type: {}'.format(item_type))
    #     LOGGER.debug('side: {}'.format(side))
    #     return naming_convention.get_name(core_name, item_type, side)

    @property
    def root_pymel_limb(self):
        return self.get_existing_root_pymel_limb()

    @property
    def asset_name(self):
        """
        Return character_name of the root LimbLoc in the scene if any.
        :return: character_name or None if no root in the scene
        :rtype: str, unicode, None
        """
        root_pymel_limb = self.get_existing_root_pymel_limb()
        if root_pymel_limb is None:
            return None
        LOGGER.info('root_loc: {}'.format(root_pymel_limb))
        asset_name = root_pymel_limb.asset_name.get()
        LOGGER.info('existing_char_name: {}'.format(asset_name))
        LOGGER.info('Returning asset_name {} from pymel_limb: {}.'.format(
            asset_name, root_pymel_limb))
        return asset_name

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
    # LimbLoc functions

    @classmethod
    def get_pymel_limb(
            cls, core_name, side=None,
            naming_convention_name=DEFAULT_NAMING_CONVENTION_NAME):
        """
        Return a LimbLoc from a given name, whether it exists or not. If it
        exists, return an instance of the LimbLoc PymelNode, and if not, create
        one and return it.
        :param core_name: Core Name of the desired LimbLoc
        :type core_name: str
        :param side: Side Name of the desired LimbLoc
        :type side: str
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
        if core_name == PymonkEnum.ROOT and cls.get_existing_root_pymel_limb():
            raise ExistingRootError('Only one single Asset Root can exist '
                                    'in a scene.')
        pymel_limb = pymel_tools.get_virtual_instance_from_name(
            pymel_limb_name, PymelLimb)
        LOGGER.info('pymel_limb: {}'.format(pymel_limb))

        # Init pymel_limb mandatory settings
        pymel_limb.set_maya_joint_type_label(core_name)
        pymel_limb.set_side(side)
        pymel_limb.set_naming_convention_name(naming_convention_name)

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
    def get_root_pymel_limbs(cls):
        """
        Return a list of root_pymel_limbs
        :return:
        :rtype:
        """
        return cls.get_pymel_limbs_of_type(PymonkEnum.ROOT)

    # character_name = model_property('character_name', None)

    @classmethod
    def get_existing_root_pymel_limb(cls):
        """
        List all existing PymelLimb instances of type PymonkEnum.ROOT in the
        Maya scene.
        :return: PymelLimb instance is a root_limb exists or None
        :rtype: PymelLimb or None
        """
        root_pymel_limbs = cls.get_root_pymel_limbs()
        if not root_pymel_limbs:
            return None
        if len(root_pymel_limbs) > 1:
            raise MultipleRootsError(
                'Expected only one LimbLoc of type \'{}\', found: {}.'
                .format(PymonkEnum.ROOT, len(root_pymel_limbs)))
        return root_pymel_limbs[0]

    @classmethod
    def get_pymel_limb_dict(cls, pymel_limb):
        """
        Get a representation dict from given pymel_limb
        :param pymel_limb: PymelLimb
        :type pymel_limb: PymelLimb
        :return: representation dict with useful information to draw the limb
        such as: side, increment, segments, children and global_index, etc...
        :rtype: dict
        """
        cls.check_pymel_limb(pymel_limb)
        limb_dict = {'side': pymel_limb.get_side_name(),
                     'increment': pymel_limb.increment,
                     'segments': pymel_limb.segments,
                     'children': len(pymel_limb.get_children()),
                     'global_index': pymel_limb.global_index}
        return limb_dict

    @classmethod
    def get_pymel_limbs_dict(cls, pymel_limbs):
        """
        Get a dict of limb_dicts from given PymelLimb instance as value,
        associated with the PymelLimb name as dict key.
        :param pymel_limbs: list of PymelLimb instances
        :type pymel_limbs: list
        :return: dict of limbs dicts associated with given PymelLimb names
        :rtype: dict
        """
        limbs_dict = {}
        for limb_loc in pymel_limbs:
            limbs_dict[limb_loc] = cls.get_pymel_limb_dict(limb_loc)
        return limbs_dict

    # @classmethod
    # def get_hierarchy_dict(cls, pymel_limb):
    #     """
    #     turn the maya hierarchy from the limb_loc into a dict that will
    #     include the
    #     values in the safe model (obsolete ?) and it's children
    #     :param pymel_limb: LimbLoc instance
    #     :type pymel_limb: PymelLimb
    #     :return: dict
    #     """
    #     if not isinstance(pymel_limb, PymelLimb):
    #         raise TypeError('Expected a LimbLoc, got {}'.format(type(
    #             pymel_limb)))
    #
    #     hierarchy_dict = {'safe_model': str(pymel_limb._safe_model.get())}
    #     if not pm.listRelatives(pymel_limb, type=pm.nt.Transform):
    #         hierarchy_dict['children'] = []
    #     else:
    #         children_dict = {}
    #         for child_loc in pm.listRelatives(pymel_limb, type=pm.nt.Transform):
    #             # recursive function to get all the information from the
    #             # children
    #             children_dict[str(child_loc)] = \
    #                 cls.get_hierarchy_dict(child_loc)
    #         hierarchy_dict['children'] = children_dict
    #     return hierarchy_dict

    @staticmethod
    def get_limb_color(pymel_limb):
        """
        Get the color attribute stored in given PymelLimb
        :param pymel_limb: pymel_limb instance
        :type pymel_limb: PymelLimb
        :return: color name
        :rtype: str
        """
        LOGGER.info('pymel_limb: {}'.format(pymel_limb))
        return pymel_limb.color.get()

    @classmethod
    def get_root_pymel_limb(
            cls, side=None,
            naming_convention_name=DEFAULT_NAMING_CONVENTION_NAME):
        """
        Return an already existing or a new PymelLimb instance with 'root' type
        :return: PymelLimb instance with 'root' type
        :rtype: PymelLimb
        """
        LOGGER.info('Getting root_pymel_limb...')
        return cls.get_pymel_limb(
            PymonkEnum.ROOT, side=side,
            naming_convention_name=naming_convention_name)

    @classmethod
    def create_new_limb_loc(cls, limb_type, side=None):
        if limb_type == PymonkEnum.ROOT:
            raise TypeError('Please use create_char function to create root '
                            'LimbLoc.')
        new_limb_loc = cls.get_pymel_limb(limb_type, side=side)
        LOGGER.info('new_limb_loc: {}'.format(new_limb_loc))
        # new_limb_loc.initialize(limb_type=limb_type)
        return new_limb_loc

    @classmethod
    def create_new_asset(cls):
        new_limb_loc = cls.get_pymel_limb(PymonkEnum.ROOT, side='center')
        LOGGER.info('new_limb_loc: {}'.format(new_limb_loc))
        # new_limb_loc.initialize(limb_type=limb_type)
        return new_limb_loc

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
        cls.check_pymel_limb(limb_loc)
        return limb_loc.nodeName().capitalize()

    @staticmethod
    def set_limb_graph_position(limb_loc, graph_position):
        """
        Set the limb_loc.graph_position attribute to given x,y coordinates
        :param limb_loc:
        :type limb_loc:
        :param graph_position:
        :type graph_position:
        :return:
        :rtype:
        """
        LOGGER.info('Setting graph_position {} to limb_loc {}...'.format(
            graph_position, limb_loc))
        limb_loc.graph_position.set(graph_position)

    # @staticmethod
    # def set_limb_side(limb_loc, side_name):
    #     """
    #     Ask given limb_loc instance to set its side to side_name
    #     :param limb_loc: limb loc instance
    #     :type limb_loc: LimbLoc
    #     :param side_name: side name ('Left', 'Right', 'Center', None)
    #     :type side_name: str or None
    #     """
    #     limb_loc.set_side(side_name)


# def limb_loc_property(node_type, node=None):
#     """
#     Add a settable property on model
#
#     :return: class property
#     :rtype: property
#     """
#     @property
#     def pro(self):
#         LOGGER.debug('Getting {} ({}) val...'.format(node_type, type(node_type)))
#         if not self.eye_loc:
#             raise RuntimeError('No self.eye_loc: {}'.format(self.eye_loc))
#         # return self.eye_loc.get_value(node_type)
#         return self.eye_loc.get_limb_loc_attribute_single_connection(node_type)
#
#     if node is None:
#         @pro.setter
#         def pro(self, node):
#             LOGGER.warning('Setting {} ({}) to None.'.format(node_type, type(node_type)))
#             if not self.eye_loc:
#                 raise RuntimeError('No self.eye_loc: {}'.format(self.eye_loc))
#             # self.eye_loc.set_value(node_type, node)
#             self.eye_loc.connect_node(node, node_type)
#     else:
#         @pro.setter
#         def pro(self, node):
#             LOGGER.debug('Setting {} ({}) to val: {} ({}).'.format(
#                 node_type, type(node_type), node, type(node)))
#             LOGGER.debug('self.eye_loc: {} ({})'.format(
#                 self.eye_loc, type(self.eye_loc)))
#             if not self.eye_loc:
#                 raise RuntimeError('No self.eye_loc: {}'.format(self.eye_loc))
#             # self.eye_loc.set_value(node_type, node)
#             self.eye_loc.connect_node(node, node_type)
#
#             LOGGER.debug('Getting output_val back...')
#             output_val = self.eye_loc.get_value(node_type)
#             LOGGER.debug('output_val: {}'.format(output_val, type(output_val)))
#     return pro
