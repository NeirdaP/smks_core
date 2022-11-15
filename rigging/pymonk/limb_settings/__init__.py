from .body_limbs import BODY_LIMB_TYPES as _BODY_LIMB_TYPES
from .facial_limbs import FACIAL_LIMB_TYPES as _FACIAL_LIMB_TYPES
from .base_limb.limb_exceptions import AssetNameError


class LimbSettings():
    BODY_LIMB_TYPES = tuple(_BODY_LIMB_TYPES)
    FACIAL_LIMB_TYPES = tuple(_FACIAL_LIMB_TYPES)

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

    @classmethod
    def get_types(cls):
        return cls.LIMB_TYPES

    @classmethod
    def get_names(cls):
        return cls.LIMB_TYPE_NAMES

    @classmethod
    def classes_dict(cls):
        return cls.LIMB_CLASSES

    @classmethod
    def get_from_name(cls, limb_type):
        return cls.LIMB_CLASSES.get(limb_type)

    @classmethod
    def get_from_index(cls, index):
        return cls.LIMB_TYPES.index(index)
