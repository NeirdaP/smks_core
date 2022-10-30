import pymel.core as pm
from smks_core.logging import LOGGER
from smks_core.utils.maya import pymel_tools
# from smks_core.rigging.pymonk.limbs import LIMB_TYPE_NAMES
from smks_core.rigging.pymonk.limbs.maya_limb.pymel_limb import PymelLimb
from smks_core.naming_conventions import DEFAULT_NAMING_CONVENTION_NAME
from smks_core.naming_conventions import get_convention
# from .guide import GuideBuilder
# from .rig import RigBuilder
# from .guide import ExistingGuidesError


class PymelLimbController(object):
    """
    Holds every attribute, method and property relative to the Char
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

    @staticmethod
    def check_limb_loc(item):
        if not isinstance(item, PymelLimb):
            raise TypeError('Expected instance of LimbLoc, got {}'.format(
                type(item)))

    @property
    def root_loc(self):
        return self.get_existing_root_loc()

    # @property
    # def limb_types(self):
    #     return LIMB_TYPE_NAMES

    # LimbLoc functions
    @staticmethod
    def get_limb_loc(
            core_name, side=None,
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
        LOGGER.info('Getting limb_loc...')
        LOGGER.info('core_name: {}'.format(core_name))
        LOGGER.info('side: {} ({})'.format(side, type(side)))

        naming_convention = get_convention(naming_convention_name)
        LOGGER.info('naming_convention: {}'.format(naming_convention))

        # Build limb_loc name
        limb_loc_name = naming_convention.get_name(
            core_name, 'limb', side=side, extra_part='')

        LOGGER.info('Getting LimbLoc instance from name {} ...'.format(
            limb_loc_name))
        limb_loc_instance = pymel_tools.get_virtual_instance_from_name(
            limb_loc_name, PymelLimb)
        LOGGER.info('limb_loc_instance: {}'.format(limb_loc_instance))

        # Init limb_loc mandatory settings
        limb_loc_instance.set_maya_joint_type_label(core_name)
        limb_loc_instance.set_side(side)
        limb_loc_instance.set_naming_convention_name(naming_convention_name)

        return limb_loc_instance

    @staticmethod
    def list_limb_locs():
        """
        List all existing instances of CharLoc in the scene.
        This function needs to be decorated with registrer_virtual_class
        decorator.
        :return: All instances of CharLoc in the scene.
        :rtype: list
        """
        return pymel_tools.list_virtual_instances(PymelLimb)

    @classmethod
    def get_limb_locs_of_type(cls, limb_type):
        """
        Return a list of limb_loc instances of the given limb_type
        :param limb_type: limb_type
        :type limb_type: str, unicode
        :return: list of limb_loc instances
        :rtype: list
        """
        limb_locs_of_type = []
        for _limb_loc in cls.list_limb_locs():
            # if _limb_loc.limb_type.get() == limb_type:
            if _limb_loc.otherType.get() == limb_type:
                limb_locs_of_type.append(_limb_loc)
        return limb_locs_of_type

    @classmethod
    def list_root_locs(cls):
        """
        Return a list of root_locs
        :return:
        :rtype:
        """
        root_locs = []
        for _limb_loc in cls.list_limb_locs():
            # if _limb_loc.limb_type.get() == 'root':
            if _limb_loc.otherType.get() == 'root':
                root_locs.append(_limb_loc)
        return root_locs

    @staticmethod
    def limb_loc_hierarchy_to_dict(limb_loc):
        """
        turn the maya hierarchy from the limb_loc into a dict that will
        include the
        values in the safe model (obsolete ?) and it's children
        :param limb_loc: LimbLoc instance
        :type limb_loc: PymelLimb
        :return: dict
        """
        if not isinstance(limb_loc, PymelLimb):
            raise TypeError('Expected a LimbLoc, got {}'.format(type(limb_loc)))

        hierarchy_dict = {
            'safe_model': str(limb_loc._safe_model.get())
        }
        if not pm.listRelatives(limb_loc_name, type=pm.nt.Transform):
            hierarchy_dict['children'] = []
        else:
            children_dict = {}
            for child_loc in pm.listRelatives(limb_loc_name,
                                              type=pm.nt.Transform):
                # recursive function to get all the informations from the
                # children
                children_dict[str(child_loc)] = limb_loc_hierarchy_to_dict(
                    str(child_loc))
            hierarchy_dict['children'] = children_dict
        return hierarchy_dict

    # character_name = model_property('character_name', None)

    @classmethod
    def get_limb_dict(cls, limb_loc_instance):
        cls.check_limb_loc(limb_loc_instance)
        limb_dict = {}
        limb_dict['side'] = limb_loc_instance.get_side_name()
        limb_dict['increment'] = limb_loc_instance.increment
        limb_dict['segments'] = limb_loc_instance.segments
        limb_dict['children'] = len(limb_loc_instance.get_children())
        limb_dict['global_index'] = limb_loc_instance.global_index
        return limb_dict

    @staticmethod
    def get_limb_color(limb_instance):
        # return self.model.get_limb_color(limb_instance)
        LOGGER.info('limb_instance: {}'.format(limb_instance))
        return limb_instance.color.get()
        # raise NotImplementedError('Please implement first.')

    @classmethod
    def get_current_limbs_dict(cls, limb_locs):
        """
        Get a list of limb_dicts from given limb_locs list
        :param limb_locs: list of limb_loc instances
        :type limb_locs: list
        :return:
        :rtype:
        """
        limbs_dict = {}
        for limb_loc in limb_locs:
            limbs_dict[limb_loc] = cls.get_limb_dict(limb_loc)
        return limbs_dict

    @classmethod
    def get_root_loc(
            cls, side=None,
            naming_convention_name=DEFAULT_NAMING_CONVENTION_NAME):
        """
        Return an already existing or a new RootLoc instance
        :return: Pymel VirtualClass RootLoc instance
        :rtype: RootLoc
        """
        LOGGER.info('Getting root_loc...')
        return cls.get_limb_loc(
            'root', side=side, naming_convention_name=naming_convention_name)

    @classmethod
    def get_existing_root_loc(cls):
        """
        List all existing instances of LimbLoc with 'root' limb_type in the
        scene.
        :return: LimbLoc instance or None
        :rtype: LimbLoc, None
        """
        root_locs = cls.list_root_locs()
        if not root_locs:
            return None
        if len(root_locs) > 1:
            raise RuntimeError('Expected only one LimbLoc of type \'root\', '
                               'found: {}.'.format(len(root_locs)))
        return root_locs[0]

    @property
    def asset_name(self):
        """
        Return character_name of the root LimbLoc in the scene if any.
        :return: character_name or None if no root in the scene
        :rtype: str, unicode, None
        """
        root_loc = self.get_existing_root_loc()
        if root_loc is None:
            return None
        LOGGER.info('root_loc: {}'.format(root_loc))
        character_name = root_loc.asset_name.get()
        LOGGER.info('existing_char_name: {}'.format(character_name))
        LOGGER.info('Returning character_name {} from root_loc {}.'.format(
            character_name, root_loc))
        return character_name

    @classmethod
    def create_new_limb_loc(cls, limb_type, side=None):
        if limb_type == 'root':
            raise TypeError('Please use create_char function to create root '
                            'LimbLoc.')
        new_limb_loc = cls.get_limb_loc(limb_type, side=side)
        LOGGER.info('new_limb_loc: {}'.format(new_limb_loc))
        # new_limb_loc.initialize(limb_type=limb_type)
        return new_limb_loc

    @classmethod
    def _create_character(cls, character_name):
        """
        Create a new limb_loc and initializes it with limb_type 'root' and given
        name as character_name. Only one limb_loc of limb_type 'root' can exist
        in a Scene
        :param character_name: the name of the new character
        :type character_name: str, unicode
        :raises RuntimeError: if a root_loc already exists.
        :return: limb_loc of limb_type 'root'
        :rtype: PymelLimb
        """
        root_locs = cls.get_existing_root_loc()
        if root_locs:
            raise RuntimeError('Only one character can be created per Scene. '
                               'Please rename existing character \'{}\' or '
                               'delete it before creating a new one.'.format(
                                root_locs))
        LOGGER.debug('Creating new char named: {}...'.format(character_name))
        # Initialize Root Limb
        new_root_loc = cls.get_root_loc()
        LOGGER.info('new_root_loc: {}'.format(new_root_loc))
        # new_root_loc.initialize(limb_type='root', character_name=character_name)

    @classmethod
    def get_limb_loc_from_name(cls, name):
        """
        Return a root_loc instance if it holds the required name
        :param name: limb name awaited to be stored in root_loc attribute
        :type name: str, unicode
        :return: RootLoc instance associated with character_name
        :rtype: RootLoc
        """
        limb_locs = cls.list_limb_locs()
        for limb_loc in limb_locs:
            if limb_loc.name() == name:
                return limb_loc

    @classmethod
    def get_selected_limb_locs(cls):
        """
        Return a list of selected limb_locs
        :return: selected limb_locs
        :rtype: list
        """
        limb_locs = cls.list_limb_locs()
        return pm.ls(limb_locs, sl=True)

    @classmethod
    def get_selected_limb_locs_of_type(cls, limb_type):
        """
        Return a list of selected limb_locs
        :return: selected limb_locs
        :rtype: list
        """
        limb_type_locs = cls.get_limb_locs_of_type(limb_type)
        return pm.ls(limb_type_locs, sl=True)

    @classmethod
    def get_limb_name(cls, limb_loc):
        cls.check_limb_loc(limb_loc)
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
