"""

"""
from smks_core.logging import LOGGER
from smks_core.naming_conventions import DEFAULT_NAMING_CONVENTION_NAME
from .body_limbs import BODY_LIMB_TYPES
from .facial_limbs import FACIAL_LIMB_TYPES
from .maya_limb import PymelLimbController
from smks_core.rigging.pymonk.pymonk_enum import PymonkEnum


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


class LimbController(PymelLimbController):
    """
    Class that couple a Limb instance with an already existing or new Limb Loc
    instance.
    """
    def __init__(self):
        super(LimbController, self).__init__()

    @property
    def root_limb(self):
        pymel_limb = PymelLimbController.get_existing_root_pymel_limb()
        LOGGER.info('pymel_limb: {}'.format(pymel_limb))
        if pymel_limb:
            return self.get_limb(
                PymonkEnum.ROOT, limb_side='center', pymel_limb=pymel_limb)
        else:
            return None

    @property
    def limb_types(self):
        return LIMB_TYPE_NAMES

    @classmethod
    def get_limb(cls, limb_type, limb_side=None, pymel_limb=None,
                 asset_name=None,
                 naming_convention_name=DEFAULT_NAMING_CONVENTION_NAME):
        limb_class = LIMB_CLASSES.get(limb_type)
        limb_instance = limb_class()
        if pymel_limb is None:
            # Get a new limb_loc
            pymel_limb = cls.get_pymel_limb(
                core_name=limb_type,
                side=limb_side,
                naming_convention_name=naming_convention_name)
            # Initialize limb_loc from limb's default
            limb_instance.set_pymel_limb(pymel_limb, asset_name=asset_name)
        else:
            limb_instance.set_limb_from_pymel_limb(pymel_limb)

        LOGGER.info('limb_instance.side: {}'.format(limb_instance.side))
        LOGGER.info('limb_instance.naming_convention: {}'.format(
            limb_instance.naming_convention))
        LOGGER.info('limb_instance.name: {}'.format(limb_instance.name))
        # LOGGER.info('limb_instance.side: {}'.format(limb_instance.side))

        return limb_instance

    def get_root_limb(self):
        return []

    def add_child_limb_of_type(self, limb, child_limb_type):
        """
        Create a new limb and add it as a child of given limb
        :param limb: PymelLimb instance to be parent of the new child_limb
        :type limb: PymelLimb
        :param child_limb_type: limb type name
        :type child_limb_type: str
        """

        # Check that given limb is a PymelLimb instance
        self.check_pymel_limb(limb)

        new_child_limb = self.create_new_limb_loc(child_limb_type)
        LOGGER.info('new_child_limb: {}'.format(new_child_limb))

        # Check that given new_child_limb is a PymelLimb instance
        self.check_pymel_limb(new_child_limb)

        # Make new_child_limb an actual child of limb
        new_child_limb.setParent(limb)
