"""

"""
from smks_core.logging import LOGGER
from smks_core.naming_conventions import DEFAULT_NAMING_CONVENTION_NAME
from .body_limbs import BODY_LIMB_TYPES
from .facial_limbs import FACIAL_LIMB_TYPES
from .limb_loc_controller import LimbLocController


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


class LimbController(LimbLocController):
    """
    Class that couple a Limb instance with an already existing or new Limb Loc
    instance.
    """
    def __init__(self):
        super(LimbController, self).__init__()

    @classmethod
    def get_limb(cls, limb_type, limb_side=None, limb_loc=None,
                 asset_name=None,
                 naming_convention_name=DEFAULT_NAMING_CONVENTION_NAME):
        limb_class = LIMB_CLASSES.get(limb_type)
        limb_instance = limb_class()
        if limb_loc is None:
            # Get a new limb_loc
            limb_loc = cls.get_limb_loc(
                core_name=limb_type,
                side=limb_side,
                naming_convention_name=naming_convention_name)
            # Initialize limb_loc from limb's default
            limb_instance.set_limb_loc(limb_loc, asset_name=asset_name)
        else:
            limb_instance.set_limb_from_limb_loc(limb_loc)

        LOGGER.info('limb_instance.side: {}'.format(limb_instance.side))
        LOGGER.info('limb_instance.naming_convention: {}'.format(
            limb_instance.naming_convention))
        LOGGER.info('limb_instance.name: {}'.format(limb_instance.side))
        # LOGGER.info('limb_instance.side: {}'.format(limb_instance.side))

        return limb_instance
