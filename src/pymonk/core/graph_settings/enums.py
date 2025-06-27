from enum import Enum

from smks_core.src.python.maths.vectors.data_formats import Vector2


class OutlineStyle(Enum):
    SOLID_LINE = 0
    DOT_LINE = 1


class GraphicsSceneSetting:
    GRID_UNIT = 50


class GridSettings:
    GRID_SIZE = 10
    GRID_STEP = 10


class LimbNodeSetting:
    UNIT = 50
    CORNER_RADIUS = 10
    MARGIN = 3
    OUTLINE_STYLE = OutlineStyle.SOLID_LINE


class BadgeNodeSetting:
    UNIT = 25  # GRID_UNIT // 2
    UNITS = Vector2(1, 1)  # badges are only 1 unit on each axis
    CORNER_RADIUS = 5  # GraphSettings.CORNER_RADIUS // 2
    MARGIN = 1
    OUTLINE_STYLE = OutlineStyle.DOT_LINE

class BendExtremeSetting:
    BEND_EXTREME_UNIT = 37  # GraphSettings.GRID_UNIT * 0.75



