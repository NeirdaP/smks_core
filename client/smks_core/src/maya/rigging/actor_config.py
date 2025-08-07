from enum import Enum

from smks_core.src.maya.naming_conventions.constants import (
    DEFAULT_NAMING_CONVENTION)


class ActorizeMode(Enum):
    CONSTRAINTS = 0
    MATRIX = 1


DEFAULT_SHAPE = 'Square'
DEFAULT_COLOR = 'yellow'
CONTROLLERS_DICT = {DEFAULT_NAMING_CONVENTION.get_first_controller_name():
                        {'color': 'green'},
                    DEFAULT_NAMING_CONVENTION.get_second_controller_name():
                        {'shape': 'Arrow4'},
                    DEFAULT_NAMING_CONVENTION.get_third_controller_name():
                        {'shape': 'Fly'}}
