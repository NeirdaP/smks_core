"""Holds the interface for the Pymonk and Rig_Eye maya_tools features to
interact with the limb system shared functionalities"""
from six import string_types

from smks_core.logging import LOGGER
from smks_core.naming_conventions import DEFAULT_NAMING_CONVENTION_NAME

from .maya_limb import PymelLimbController
from .base_limb import BaseLimb
from .body_limbs import BODY_LIMB_TYPES
from .facial_limbs import FACIAL_LIMB_TYPES
from .base_limb.limb_exceptions import MissingPymelLimbError


# Limbs involved in every type of Rigging
LIMB_TYPES = BODY_LIMB_TYPES + FACIAL_LIMB_TYPES

# String representation of every limb types
LIMB_TYPE_NAMES = []

# Dict of Singletons for every limb type name
LIMB_CLASSES = {}
for _limb_type in LIMB_TYPES:
    limb_type_name = _limb_type().name.lower()
    LIMB_TYPE_NAMES.append(limb_type_name)
    LIMB_CLASSES[limb_type_name] = _limb_type

PYMEL_LIMB_CONTROLLER = PymelLimbController()


class LimbController(object):
    """
    Class that couples a Limb instance with an already existing or new
    PymelLimb instance.
    """
    limb_types = tuple(LIMB_TYPE_NAMES)

    def __init__(self):
        super(LimbController, self).__init__()

    @property
    def root_pymel_limb(self):
        return PYMEL_LIMB_CONTROLLER.root_pymel_limb

    @property
    def root_limb(self):
        """
        Return an instance of class Root, from BaseLimb
        :return: Root Limb
        :rtype: Root
        """
        try:
            return self.get_limb_from_pymel_limb(self.root_pymel_limb)
        except MissingPymelLimbError:
            return None

    @property
    def asset_name(self):
        """
        Return the asset_name stored in the self.root_limb.asset_name attribute
        :return: asset_name or None if no root_limb is found
        :rtype: str, None
        """
        if not self.root_limb:
            return None
        else:
            LOGGER.info(
                'Getting asset_name from self.root_limb {}...'.format(
                    self.root_limb))
            asset_name = self.root_limb.asset_name
            if not isinstance(asset_name, string_types):
                raise TypeError('Expected an asset_name, got {}'.format(type(
                    asset_name)))
            return asset_name

    @property
    def limb_graph_info_attributes(self):
        return PYMEL_LIMB_CONTROLLER.limb_graph_info_attributes

    @staticmethod
    def check_pymel_limb(pymel_limb):
        return PYMEL_LIMB_CONTROLLER.check_pymel_limb(pymel_limb)

    @staticmethod
    def check_limb(limb):
        if not isinstance(limb, BaseLimb):
            raise TypeError('Expected a limb of type {}, got {}'.format(
                BaseLimb, type(limb)))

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

        LOGGER.info(
            'naming_convention_name: {}'.format(naming_convention_name))
        limb_class = LIMB_CLASSES.get(limb_type)
        if limb_class is None:
            raise TypeError('Expected a valid limb_type string ({}), '
                            'got {}'.format(LIMB_CLASSES.keys(), limb_type))
        limb = limb_class()
        if pymel_limb is None:
            # Get a new limb_loc
            pymel_limb = PYMEL_LIMB_CONTROLLER.get_pymel_limb(
                core_name=limb_type,
                side=limb_side,
                naming_convention_name=naming_convention_name)
            # Initialize limb_loc from limb's default
            limb.initialize_pymel_limb(pymel_limb, asset_name=asset_name)

            limb.set_pymel_limb(pymel_limb)

        else:
            limb.set_pymel_limb(pymel_limb)

        LOGGER.info('limb.side: {}'.format(limb.side))
        LOGGER.info('limb.naming_convention_name: {}'.format(
            limb.naming_convention_name))
        LOGGER.info('limb.naming_convention: {}'.format(
            limb.naming_convention))
        LOGGER.info('limb.name: {}'.format(limb.name))
        # LOGGER.info('limb_instance.side: {}'.format(limb_instance.side))
        return limb

    def get_limb_from_pymel_limb(self, pymel_limb):
        """
        Return a Limb from given pymel_limb instance
        :param pymel_limb: PymelLimb instance
        :type pymel_limb: PymelLimb
        :return: Limb instance
        :rtype: any Limb type
        """
        if pymel_limb is None:
            raise MissingPymelLimbError('Please set a pymel_limb first.')
        PYMEL_LIMB_CONTROLLER.check_pymel_limb(pymel_limb)
        try:
            asset_name = pymel_limb.asset_name.get()
        except AttributeError as e:
            asset_name = None
        LOGGER.info('asset_name: {}'.format(asset_name))
        return self.get_limb(
            limb_type=pymel_limb.otherType.get(),
            limb_side=pymel_limb.get_side_name(),
            pymel_limb=pymel_limb,
            asset_name=asset_name)

    @classmethod
    def get_children_limbs(cls, limb):
        """
        Return a list of Limbs that are children of given limb instance based
        on their respective pymel_limbs
        :param limb: Limb instance
        :type limb: Limb
        :return: list of Limbs that are children of given limb instance
        :rtype: list
        """
        return [
            cls.get_limb_from_pymel_limb(child_pymel_limb)
            for child_pymel_limb in limb.pymel_limb.children
        ]

    @staticmethod
    def add_child_limb_of_type(limb, child_limb_type):
        """
        Create a new limb and add it as a child of given limb
        :param limb: PymelLimb instance to be parent of the new child_limb
        :type limb: PymelLimb
        :param child_limb_type: limb type name
        :type child_limb_type: str
        """

        # Check that given limb is a PymelLimb instance
        PYMEL_LIMB_CONTROLLER.check_pymel_limb(limb)

        new_child_limb = PYMEL_LIMB_CONTROLLER.create_new_limb_loc(
            child_limb_type)
        LOGGER.info('new_child_limb: {}'.format(new_child_limb))

        # Check that given new_child_limb is a PymelLimb instance
        PYMEL_LIMB_CONTROLLER.check_pymel_limb(new_child_limb)

        # Make new_child_limb an actual child of limb
        new_child_limb.setParent(limb)

    @staticmethod
    def set_limb_segments(limb, value):
        # if value < 1:
        #     raise ValueError('Segments value cannot be inferior to 1.')
        limb.segments = value
