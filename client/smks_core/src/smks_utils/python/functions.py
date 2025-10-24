# Standard Libraries
from collections import namedtuple
from typing import Callable

# Core - Python
from smks_core.src.smks_utils.python.strings import (get_nice_name_from_lower_snake_case,
                                                     remove_leading_underscore)


# Define the Message namedtuple
Message = namedtuple('Message', ['start', 'success', 'fail', 'stopped'])


def get_nice_name_from_function(func: Callable):
    """
    Split given function name at underscores and return a nice name using
    spaces
    """
    return get_nice_name_from_lower_snake_case(func.__name__)


def get_icon_name_from_function(func: Callable):
    return remove_leading_underscore(func.__name__)


def get_tool_tip_from_function(func: Callable):
    tool_tip = func.__doc__
    if tool_tip:
        tool_tip = tool_tip.strip()
    return str(tool_tip)
