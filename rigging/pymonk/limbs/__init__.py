"""

"""
from .body_limbs import BODY_LIMB_TYPES
from .facial_limbs import FACIAL_LIMB_TYPES


# Limbs involved in every type of Rigging
LIMB_TYPES = BODY_LIMB_TYPES + FACIAL_LIMB_TYPES

# String representation of every limb types
LIMB_TYPE_NAMES = []

# Dict of Singletons for every limb type name
LIMB_INSTANCES = {}
for limb_type in LIMB_TYPES:
    limb_type_name = limb_type().name.lower()
    LIMB_TYPE_NAMES.append(limb_type_name)
    LIMB_INSTANCES[limb_type_name] = limb_type
