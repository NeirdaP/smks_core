from enum import Enum

from smks_core.src.maya.naming_conventions.karlab import Karlab
from smks_core.src.maya.naming_conventions.rabbids import Rabbids
from smks_core.src.maya.naming_conventions.supamonks import Supamonks



class NamingConventionName(Enum):
    SUPAMONKS = Supamonks.class_name()
    RABBIDS = Rabbids.class_name()
    KARLAB = Karlab.class_name()


class NamingConventionInstance(Enum):
    SUPAMONKS = Supamonks()
    RABBIDS = Rabbids()
    KARLAB = Karlab()


class DefaultNames:
    TRANSFORM = 'new_null#'
    GROUP = 'new_group#'
    JOINT = 'new_joint#'
    BASE_JOINT = 'new_joint#'
    CONTROLLER = 'new_controller#'
