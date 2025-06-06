from .eyebrow import Eyebrow
from .jaw import Jaw
from .jaw_squash import JawSquash
from .lower_eyelid import LowerEyelid
# from .lower_lip import _LowerLip_DEBUG
from .mouth import Mouth
from .nose import Nose
from .nostril import Nostril
from .upper_eyelid import UpperEyelid
from .upper_jaw import UpperJaw
# from .upper_lip import _UpperLip_DEBUG

# Limbs involved in Facial Rigging
FACIAL_LIMB_TYPES = (
    Eyebrow,
    UpperEyelid,
    LowerEyelid,
    Nose,
    Nostril,
    # _UpperLip_DEBUG,
    Mouth,
    # _LowerLip_DEBUG,
    Jaw,
    JawSquash,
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
