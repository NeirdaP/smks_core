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
    CENTER = 0
    LEFT = 1
    RIGHT = 2
    NONE = 3
    EXPLICIT_CENTER = 4
    SPECIAL_CENTER = 5
