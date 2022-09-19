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
from .facial_limbs.eye import Eye
from .facial_limbs.mouth import Mouth

BODY_LIMB_TYPES = (
    Root,
    Spine,
    Neck,
    Head,
)
FACIAL_LIMB_TYPES = (
    Eye,
    Mouth,
)
LIMB_TYPES = BODY_LIMB_TYPES + FACIAL_LIMB_TYPES
LIMB_TYPE_NAMES = []
LIMB_INSTANCES = {}
for limb_type in LIMB_TYPES:
    limb_type_name = limb_type().name.lower()
    LIMB_TYPE_NAMES.append(limb_type_name)
    LIMB_INSTANCES[limb_type_name] = limb_type
