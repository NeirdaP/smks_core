"""Maya Library."""
from smks_core.src.maya.enums import MayaColorNames

ROOT_NS = ':'
SHARED_REF_NODE = 'sharedReferenceNode'
SIDE_INDEX = 0
SIDES = 'lrc'
MAYA_COLORS = [(MayaColorNames.GREY, (0.50, 0.50, 0.50)),
               (MayaColorNames.BLACK, (0.00, 0.00, 0.00)),
               (MayaColorNames.DARK_GREY, (0.25, 0.25, 0.25)),
               (MayaColorNames.LIGHT_GREY, (0.50, 0.50, 0.50)),
               (MayaColorNames.DARK_RED, (0.61, 0.00, 0.16)),
               (MayaColorNames.DARK_BLUE, (0.00, 0.02, 0.38)),
               (MayaColorNames.BLUE, (0.00, 0.00, 1.00)),
               (MayaColorNames.DARK_GREEN, (0.00, 0.27, 0.10)),
               (MayaColorNames.DARK_PURPLE, (0.15, 0.00, 0.26)),
               (MayaColorNames.FUCHSIA, (0.78, 0.00, 0.78)),
               (MayaColorNames.BROWN, (0.54, 0.28, 0.20)),
               (MayaColorNames.DARK_BROWN, (0.25, 0.14, 0.12)),
               (MayaColorNames.BROWN_RED, (0.60, 0.15, 0.00)),
               (MayaColorNames.RED, (1.00, 0.00, 0.00)),
               (MayaColorNames.GREEN, (0.00, 1.00, 0.00)),
               (MayaColorNames.FADE_BLUE, (0.00, 0.25, 0.60)),
               (MayaColorNames.WHITE, (1.00, 1.00, 1.00)),
               (MayaColorNames.YELLOW, (1.00, 1.00, 0.00)),
               (MayaColorNames.LIGHT_BLUE, (0.39, 0.86, 1.00)),
               (MayaColorNames.LIGHT_GREEN, (0.26, 1.00, 0.64)),
               (MayaColorNames.PINK, (1.00, 0.69, 0.69)),
               (MayaColorNames.ORANGE, (0.89, 0.67, 0.47)),
               (MayaColorNames.LIGHT_YELLOW, (1.00, 1.00, 0.39)),
               (MayaColorNames.FADE_GREEN, (0.00, 0.60, 0.33)),
               (MayaColorNames.LIGHT_BROWN, (0.63, 0.42, 0.19)),
               (MayaColorNames.KHAKI, (0.62, 0.63, 0.19)),
               (MayaColorNames.GREEN, (0.41, 0.63, 0.19)),
               (MayaColorNames.BLUE_GREEN, (0.19, 0.63, 0.36)),
               (MayaColorNames.TURQUOISE, (0.19, 0.63, 0.63)),
               (MayaColorNames.LIGHT_FADE_BLUE, (0.19, 0.40, 0.63)),
               (MayaColorNames.PURPLE, (0.43, 0.19, 0.63)),
               (MayaColorNames.MAUVE, (0.63, 0.19, 0.42))]
MAYA_COLOR_INDICES = {color: i for i, (color, rgb) in enumerate(MAYA_COLORS)}
