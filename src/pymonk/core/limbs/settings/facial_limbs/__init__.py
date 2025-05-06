from .eyebrow import Eyebrow
from .jaw import Jaw
from .lower_eyelid import LowerEyelid
from .lower_lip import LowerLip
from .mouth import Mouth
from .nose import Nose
from .nostril import Nostril
from .upper_eyelid import UpperEyelid
from .upper_jaw import UpperJaw
from .upper_lip import UpperLip

# Limbs involved in Facial Rigging
FACIAL_LIMB_TYPES = (
    Eyebrow,
    UpperEyelid,
    LowerEyelid,
    Nose,
    Nostril,
    UpperLip,
    Mouth,
    LowerLip,
    Jaw,
    UpperJaw,
    # MouthCorner,
    # Brow,
    # LidHigh,
    # LidLow,
    # LipHigh,
    # LipLow,
    # EyeCornerIn,
    # EyeCornerOut,
)
