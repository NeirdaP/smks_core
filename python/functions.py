from collections import namedtuple
from typing import Tuple, Callable

from smks_core.python.lists import print_list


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

    action_name = None
    start_parts = []
    end_parts = []
    for name_part in name_parts:
        if name_part and action_name is None:
            if name_part.endswith('e'):
                action_name = name_part[:-1]  # Final e clashes with suffixes.
            else:
                action_name = name_part
        elif name_part:
            start_parts.append(name_part)
            end_parts.append(name_part)

    start_action = action_name + 'ing'
    end_action_name = action_name
    if end_action_name.endswith('y'):
        end_action_name = f'{end_action_name[:-1]}i'
    end_action = end_action_name + 'ed'

    start_parts.insert(0, start_action.capitalize())

    end_parts.insert(0, end_action)
    end_parts.insert(0, 'Successfully')

    start = ' '.join(start_parts)
    success = ' '.join(end_parts)
    fail = f'{start} failed'

    return Message(start=start, success=success, fail=fail)
