from enum import Enum


class PluralSuffix(Enum):
    S = 's'
    ES = 'es'
    IES = 'ies'


class SingularSuffix(Enum):
    Y = 'y'


class Side:
    LEFT = 'left'
    RIGHT = 'right'
    CENTER = 'center'


class SideName(Enum):
    """Side full name ('left', 'right', 'center')"""
    CENTER = Side.CENTER
    LEFT = Side.LEFT
    RIGHT = Side.RIGHT
    NONE = 'none'
    EXPLICIT_CENTER = 'explicit_center'
    SPECIAL_CENTER = 'special_center'
