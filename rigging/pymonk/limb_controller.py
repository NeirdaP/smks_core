from smks_core.logging import LOGGER
from . import LIMB_TYPE_NAMES
from . import LimbLoc
from . import get_limb_loc
from . import list_root_locs
from . import list_limb_locs
from . import GuideBuilder


class LimbController(object):
    """
    Holds every attribute, method and property relative to the Char
    """

    def __init__(self):
        super(LimbController, self).__init__()
        self._model = None

    # @property
    # def selected_char_instance(self):
    #     return self.model.get_char_instance(self.selected_char_name)

    # @property
    # def selected_root_loc(self):
    #     return self.model.selected_root_loc(self.selected_char_name)

    @property
    def model(self):
        return self._model

    @staticmethod
    def check_limb_loc(item):
        if not isinstance(item, LimbLoc):
            raise TypeError('Expected instance of LimbLoc, got {}'.format(
                type(item)))

    @property
    def root_loc(self):
        return self.get_existing_root_loc()

    @property
    def limb_types(self):
        return LIMB_TYPE_NAMES

    # character_name = model_property('character_name', None)

    def get_limb_dict(self, limb_loc_instance):
        self.check_limb_loc(limb_loc_instance)
        limb_dict = {}
        limb_dict['side'] = limb_loc_instance.get_side_name()
        limb_dict['increment'] = limb_loc_instance.increment
        limb_dict['segments'] = limb_loc_instance.segments
        limb_dict['children'] = len(limb_loc_instance.get_children())
        limb_dict['global_index'] = limb_loc_instance.global_index
        return limb_dict

    def get_limb_color(self, limb_instance):
        # return self.model.get_limb_color(limb_instance)
        LOGGER.info('limb_instance: {}'.format(limb_instance))
        return limb_instance.color.get()
        # raise NotImplementedError('Please implement first.')

    def get_current_limbs_dict(self, limb_locs):
        """
        Get a list of limb_dicts from given limb_locs list
        :param limb_locs: list of limb_loc instances
        :type limb_locs: list
        :return:
        :rtype:
        """
        limbs_dict = {}
        for limb_loc in limb_locs:
            limbs_dict[limb_loc] = self.get_limb_dict(limb_loc)
        return limbs_dict

    @staticmethod
    def get_root_loc():
        """
        Return an already existing or a new RootLoc instance
        :return: Pymel VirtualClass RootLoc instance
        :rtype: RootLoc
        """
        LOGGER.info('Getting root_loc...')
        return get_limb_loc('root')

    @staticmethod
    def get_existing_root_loc():
        """
        List all existing instances of LimbLoc with 'root' limb_type in the
        scene.
        :return: LimbLoc instance or None
        :rtype: LimbLoc, None
        """
        root_locs = list_root_locs()
        if not root_locs:
            return None
        if len(root_locs) > 1:
            raise RuntimeError('Expected only one LimbLoc of type \'root\', '
                               'found: {}.'.format(len(root_locs)))
        return root_locs[0]

    @property
    def character_name(self):
        """
        Return character_name of the root LimbLoc in the scene if any.
        :return: character_name or None if no root in the scene
        :rtype: str, unicode, None
        """
        root_loc = self.get_existing_root_loc()
        if root_loc is None:
            return None
        LOGGER.info('root_loc: {}'.format(root_loc))
        character_name = root_loc.character_name.get()
        LOGGER.info('existing_char_name: {}'.format(character_name))
        LOGGER.info('Returning character_name {} from root_loc {}.'.format(
            character_name, root_loc))
        return character_name

    @classmethod
    def create_new_limb_loc(cls, limb_type):
        if limb_type == 'root':
            raise TypeError('Please use create_char function to create root '
                            'LimbLoc.')
        new_limb_loc = get_limb_loc(limb_type)
        LOGGER.info('new_limb_loc: {}'.format(new_limb_loc))
        new_limb_loc.initialize(limb_type=limb_type)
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
        :rtype: LimbLoc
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
        new_root_loc.initialize(limb_type='root', character_name=character_name)

    @classmethod
    def get_limb_loc_from_name(cls, name):
        """
        Return a root_loc instance if it holds the required name
        :param name: limb name awaited to be stored in root_loc attribute
        :type name: str, unicode
        :return: RootLoc instance associated with character_name
        :rtype: RootLoc
        """
        limb_locs = list_limb_locs()
        for limb_loc in limb_locs:
            if limb_loc.name() == name:
                return limb_loc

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

    @staticmethod
    def set_limb_side(limb_loc, side_name):
        """
        Ask given limb_loc instance to set its side to side_name
        :param limb_loc: limb loc instance
        :type limb_loc: LimbLoc
        :param side_name: side name ('Left', 'Right', 'Center', None)
        :type side_name: str or None
        """
        limb_loc.set_side(side_name)

    @staticmethod
    def create_limb_guides(limb_loc, rebuild=False):
        """
        Create given limb's guides
        :param limb_loc: limb loc
        :type limb_loc: LimbLoc
        :param rebuild: rebuild state (True/False)
        :type rebuild: boolean
        """
        # Create an instance of GuideBuilder
        guide_builder = GuideBuilder(limb_loc)

        # Ask the guide_builder to create the guides
        guide_builder.create(rebuild=rebuild)

    def create_character_guides(self, limb_loc, rebuild=False):
        """
        Create entire character's guides
        :param limb_loc: root loc instance
        :type limb_loc: LimbLoc
        :param rebuild: rebuild state (True/False)
        :type rebuild: boolean
        """
        self.create_limb_guides(limb_loc, rebuild=rebuild)
        children = limb_loc.get_children()
        if children:
            for child in children:
                LOGGER.info('Building {} guides...'.format(child))
                self.create_character_guides(child, rebuild=rebuild)

    def set_preset(self):
        self.add_child_limb(self.get_root_loc())
