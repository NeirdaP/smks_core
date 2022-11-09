from .body_limbs import BODY_LIMB_TYPES
from .facial_limbs import FACIAL_LIMB_TYPES
from .base_limb.limb_exceptions import AssetNameError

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
