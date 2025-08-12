from collections import namedtuple
from typing import Callable

from smks_core.src.linguistics.english.morphology.conjugate import (
    get_verb_past_tense)
from smks_core.src.python.strings import (get_nice_name_from_lower_snake_case,
                                          remove_leading_underscore)


# Define the Message namedtuple
Message = namedtuple('Message', ['start', 'success', 'fail'])


def get_message_from_function(func: Callable) -> Message:
    """
    Split given function's name with underscores _ and output start and end 
    message.
    Args:
        func: 

    Returns:

    """
    full_name = func.__name__

    name_parts = full_name.split('_')

    action_verb = None  # verb
    start_parts = []
    end_parts = []
    for name_part in name_parts:
        if name_part and action_verb is None:
            if name_part.endswith('e'):
                action_verb = name_part[:-1]  # Final e clashes with suffixes.
            else:
                action_verb = name_part
        elif name_part:
            start_parts.append(name_part)
            end_parts.append(name_part)

    start_action = action_verb + 'ing'
    end_action = get_verb_past_tense(action_verb)

    start_parts.insert(0, start_action.capitalize())

    end_parts.insert(0, end_action)
    end_parts.insert(0, 'Successfully')

    start = ' '.join(start_parts)
    success = ' '.join(end_parts)
    fail = f'{start} failed'

    return Message(start=start, success=success, fail=fail)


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
