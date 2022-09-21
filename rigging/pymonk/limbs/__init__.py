"""
Package that holds the generic settings for each registered limb type such as:
    - graph position
    - default colors
    - sides
"""
from .body_limbs.root import Root
from .body_limbs.spine import Spine
from .body_limbs.neck import Neck
from .body_limbs.head import Head
from .body_limbs.eye import Eye
from .facial_limbs.mouth import Mouth

# Limbs involved in Body Rigging
BODY_LIMB_TYPES = (
    Root,
    Spine,
    Neck,
    Head,
    Eye,
    # Arm,
    # Leg,
    # Hand,
    # Foot,
)

# Limbs involved in Facial Rigging
FACIAL_LIMB_TYPES = (
    Mouth,
    # MouthCorner,
    # Brow,
    # LidHigh,
    # LidLow,
    # LipHigh,
    # LipLow,
    # EyeCornerIn,
    # EyeCornerOut,
)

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
