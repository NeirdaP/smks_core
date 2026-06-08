"""Maya Library."""
# Core - Utils
from smks_core.src.smks_utils.linguistics import SideName

# Local Imports
from .enums import MayaColor, MayaColorName

ROOT_NS = ':'
SHARED_REF_NODE = 'sharedReferenceNode'
SIDE_INDEX = 0
SIDES = 'lrc'

MAYA_COLORS = list(MayaColor)
# MAYA_COLOR_INDICES = {color.name: index
#                       for index, color in enumerate(MAYA_COLORS)}
DEFAULT_SIZE = 1.0
SIDE_TO_COLOR = {SideName.CENTER: MayaColorName.YELLOW,
                 SideName.LEFT: MayaColorName.BLUE,
                 SideName.RIGHT: MayaColorName.RED}
