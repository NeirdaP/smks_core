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
from smks_core.rigging.pymonk.limbs.base_limb.limb_exceptions import \
    AssetNameError
# from .guide import GuideBuilder
# from .rig import RigBuilder
# from .guide import ExistingGuidesError

from ..body_limbs import BODY_LIMB_TYPES
from ..facial_limbs import FACIAL_LIMB_TYPES


# Limbs involved in every type of Rigging
LIMB_TYPES = BODY_LIMB_TYPES + FACIAL_LIMB_TYPES

# String representation of every limb types
LIMB_TYPE_NAMES = []

# Dict of Singletons for every limb type name
LIMB_CLASSES = {}
for _limb_type in LIMB_TYPES:
    try:
        limb_type_name = _limb_type().limb_type
    except AssetNameError:
        limb_type_name = _limb_type(asset_name='_').limb_type
    LIMB_TYPE_NAMES.append(limb_type_name)
    LIMB_CLASSES[limb_type_name] = _limb_type


class PymelLimbController(object):
    """
    Holds every attribute, method and property relative to dealing with
    PymelLimbs
    """
    limb_types = tuple(LIMB_TYPE_NAMES)

    def __init__(self):
        super(PymelLimbController, self).__init__()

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

    @classmethod
    def get_pymel_limb(
            cls, core_name, side=None, color=PymonkEnum.YELLOW,
            limb_settings=None,
            naming_convention_name=DEFAULT_NAMING_CONVENTION_NAME):
        """
        Return a LimbLoc from a given name, whether it exists or not. If it
        exists, return an instance of the LimbLoc PymelNode, and if not, create
        one and return it.
        :param core_name: Core Name of the desired LimbLoc
        :type core_name: str
        :param side: Side Name of the desired LimbLoc
        :type side: str
        :param color: Name of the desired color
        :type color: str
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

    def get_limb(self, limb_type, limb_side=None, pymel_limb=None,
                 asset_name=None,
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

        limb_class = LIMB_CLASSES.get(limb_type)
        LOGGER.info('limb_class: {}'.format(limb_class))
        if limb_class is None:
            raise TypeError('Expected a valid limb_type string ({}), '
                            'got {}'.format(LIMB_CLASSES.keys(), limb_type))

        if pymel_limb is None:
            if limb_type == PymonkEnum.ROOT:
                limb_settings = limb_class(asset_name)
            else:
                limb_settings = limb_class()
            LOGGER.info('limb_settings: {}'.format(limb_settings))

            # Get a new limb_loc
            pymel_limb = self.get_pymel_limb(
                core_name=limb_type,
                side=limb_side,
                limb_settings=limb_settings,
                naming_convention_name=naming_convention_name)

        LOGGER.info(
            'pymel_limb.get_side_name(): {}'.format(pymel_limb.get_side_name()))
        LOGGER.info(
            'pymel_limb.naming_convention_name.get(): {}'.format(
                pymel_limb.naming_convention_name.get()))
        LOGGER.info(
            'limb.naming_convention: {}'.format(pymel_limb.naming_convention))
        LOGGER.info('limb.name: {}'.format(pymel_limb.name))

        self.check_pymel_limb(pymel_limb)
        return pymel_limb

    def add_child_limb_of_type(self, pymel_limb, child_limb_type):
        """
        Create a new limb and add it as a child of given limb
        :param pymel_limb: PymelLimb instance to be parent of the new child_limb
        :type pymel_limb: PymelLimb
        :param child_limb_type: limb type name
        :type child_limb_type: str
        """

        # Check that given limb is a PymelLimb instance
        self.check_pymel_limb(pymel_limb)

        new_child_limb = self.get_limb(child_limb_type)
        LOGGER.info('new_child_limb: {}'.format(new_child_limb))

        # Make new_child_limb an actual child of limb
        new_child_limb.setParent(pymel_limb)
