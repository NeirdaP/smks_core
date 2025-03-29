"""Maya Library."""
from smks_core.src.maya.enums import MayaColorName

ROOT_NS = ':'
SHARED_REF_NODE = 'sharedReferenceNode'
SIDE_INDEX = 0
SIDES = 'lrc'
MAYA_COLORS = [(MayaColorName.GREY, (0.50, 0.50, 0.50)),
               (MayaColorName.BLACK, (0.00, 0.00, 0.00)),
               (MayaColorName.DARK_GREY, (0.25, 0.25, 0.25)),
               (MayaColorName.LIGHT_GREY, (0.50, 0.50, 0.50)),
               (MayaColorName.DARK_RED, (0.61, 0.00, 0.16)),
               (MayaColorName.DARK_BLUE, (0.00, 0.02, 0.38)),
               (MayaColorName.BLUE, (0.00, 0.00, 1.00)),
               (MayaColorName.DARK_GREEN, (0.00, 0.27, 0.10)),
               (MayaColorName.DARK_PURPLE, (0.15, 0.00, 0.26)),
               (MayaColorName.FUCHSIA, (0.78, 0.00, 0.78)),
               (MayaColorName.BROWN, (0.54, 0.28, 0.20)),
               (MayaColorName.DARK_BROWN, (0.25, 0.14, 0.12)),
               (MayaColorName.BROWN_RED, (0.60, 0.15, 0.00)),
               (MayaColorName.RED, (1.00, 0.00, 0.00)),
               (MayaColorName.GREEN, (0.00, 1.00, 0.00)),
               (MayaColorName.FADE_BLUE, (0.00, 0.25, 0.60)),
               (MayaColorName.WHITE, (1.00, 1.00, 1.00)),
               (MayaColorName.YELLOW, (1.00, 1.00, 0.00)),
               (MayaColorName.LIGHT_BLUE, (0.39, 0.86, 1.00)),
               (MayaColorName.LIGHT_GREEN, (0.26, 1.00, 0.64)),
               (MayaColorName.PINK, (1.00, 0.69, 0.69)),
               (MayaColorName.ORANGE, (0.89, 0.67, 0.47)),
               (MayaColorName.LIGHT_YELLOW, (1.00, 1.00, 0.39)),
               (MayaColorName.FADE_GREEN, (0.00, 0.60, 0.33)),
               (MayaColorName.LIGHT_BROWN, (0.63, 0.42, 0.19)),
               (MayaColorName.KHAKI, (0.62, 0.63, 0.19)),
               (MayaColorName.GREEN, (0.41, 0.63, 0.19)),
               (MayaColorName.BLUE_GREEN, (0.19, 0.63, 0.36)),
               (MayaColorName.TURQUOISE, (0.19, 0.63, 0.63)),
               (MayaColorName.LIGHT_FADE_BLUE, (0.19, 0.40, 0.63)),
               (MayaColorName.PURPLE, (0.43, 0.19, 0.63)),
               (MayaColorName.MAUVE, (0.63, 0.19, 0.42))]
MAYA_COLOR_INDICES = {color: i for i, (color, rgb) in enumerate(MAYA_COLORS)}
DEFAULT_SIZE = 1.0
