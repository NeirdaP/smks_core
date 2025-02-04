from enum import Enum


class Category(Enum):
    GUIDE = 'Guide'
    POST_GUIDE = 'PostGuide'
    MOD = 'Mod'
    RIG = 'Rig'
    POST_RIG = 'PostRig'


class GuideColorName:
    BASE = 'green'
    SPLIT = 'light blue'
    TIP = 'yellow'
    UP = 'orange'
    LOCKED = 'light grey'
    LOCK_LOC = 'red'
    CENTER = 'green'
    LEFT = 'light_blue'
    RIGHT = 'orange'
