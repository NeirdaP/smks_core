"""Holds the interface for the Pymonk and Rig_Eye maya_tools features to
interact with the limb system shared functionalities"""

from smks_core.logging import LOGGER
from smks_core.naming_conventions import DEFAULT_NAMING_CONVENTION_NAME
from smks_core.rigging.pymonk.limbs.maya_limb import PymelLimbController
from smks_core.rigging.pymonk.pymonk_enum import PymonkEnum
from smks_core.rigging.pymonk.limbs.base_limb import BaseLimb
from smks_core.rigging.pymonk.limbs.body_limbs import BODY_LIMB_TYPES
from smks_core.rigging.pymonk.limbs.facial_limbs import FACIAL_LIMB_TYPES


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


class LimbController(object):
    """
    Class that couple a Limb instance with an already existing or new Limb Loc
    instance.
    """
    def __init__(self):
        super(LimbController, self).__init__()

    @property
    def root_limb(self):
        root_pymel_limb = PymelLimbController.get_existing_root_pymel_limb()
        LOGGER.info('root_pymel_limb: {}'.format(root_pymel_limb))
        if root_pymel_limb:
            asset_name = root_pymel_limb.asset_name.get()
            LOGGER.info('asset_name: {}'.format(asset_name))
            return self.get_limb(
                PymonkEnum.ROOT, limb_side='center',
                pymel_limb=root_pymel_limb,
                asset_name=asset_name)
        else:
            return None

    @property
    def limb_types(self):
        return LIMB_TYPE_NAMES

    @property
    def asset_name(self):
        return self.root_limb.asset_name

    # @classmethod
    # def get_limb_from_pymel_limb(cls, pymel_limb):
    #     limb_type = pymel_limb.otherType.get()
    #     limb_side = pymel_limb.get_side_name()
    #
    #     return limb

    @staticmethod
    def check_pymel_limb(pymel_limb):
        return PymelLimbController.check_pymel_limb(pymel_limb)

    @staticmethod
    def check_limb(limb):
        if not isinstance(limb, BaseLimb):
            raise TypeError('Expected a limb of type {}, got {}'.format(
                BaseLimb, type(limb)))

    @staticmethod
    def get_limb(limb_type, limb_side=None, pymel_limb=None,
                 asset_name=None,
                 naming_convention_name=DEFAULT_NAMING_CONVENTION_NAME):
        limb_class = LIMB_CLASSES.get(limb_type)
        limb = limb_class()
        if pymel_limb is None:
            # Get a new limb_loc
            pymel_limb = PymelLimbController.get_pymel_limb(
                core_name=limb_type,
                side=limb_side,
                naming_convention_name=naming_convention_name)
            # Initialize limb_loc from limb's default
            limb.initialize_pymel_limb(pymel_limb, asset_name=asset_name)

            limb.set_pymel_limb(pymel_limb)
            LOGGER.info('limb.pymel_limb 1: {}'.format(limb.pymel_limb))

        else:
            limb.set_pymel_limb(pymel_limb)
        LOGGER.info('limb.pymel_limb 2: {}'.format(limb.pymel_limb))

        LOGGER.info('limb.side: {}'.format(limb.side))
        LOGGER.info('limb.naming_convention_name: {}'.format(
            limb.naming_convention_name))
        LOGGER.info('limb.naming_convention: {}'.format(
            limb.naming_convention))
        LOGGER.info('limb.name: {}'.format(limb.name))
        # LOGGER.info('limb_instance.side: {}'.format(limb_instance.side))
        return limb

    @staticmethod
    def get_root_limb():
        return []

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
        PymelLimbController.check_pymel_limb(limb)

        new_child_limb = PymelLimbController.create_new_limb_loc(
            child_limb_type)
        LOGGER.info('new_child_limb: {}'.format(new_child_limb))

        # Check that given new_child_limb is a PymelLimb instance
        PymelLimbController.check_pymel_limb(new_child_limb)

        # Make new_child_limb an actual child of limb
        new_child_limb.setParent(limb)
