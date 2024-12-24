from enum import Enum


class Category(Enum):
    GUIDE = 'Guide'
    MOD = 'Mod'
    RIG = 'Rig'
    POST_RIG = 'PostRig'


class GuideSides:
    CENTER = 'center'
    LEFT = 'left'
    RIGHT = 'right'


class GuideColors:
    BASE = 'green'
    SPLIT = 'light blue'
    TIP = 'yellow'
    UP = 'orange'
    LOCKED = 'light grey'
    LOCK_LOC = 'red'
    CENTER = 'green'
    LEFT = 'light_blue'
    RIGHT = 'orange'
