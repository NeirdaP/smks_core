"""List Tools Module."""
from typing import List, Tuple, Union, Any, Dict

from smks_core.exceptions import ListSizeError
from smks_core.logging import LOGGER, get_
from smks_core.python.object_types import check_type, check_types


def compare_attribute_lists(attr_list1, attr_list2):
    """Compare attribute lists."""
    message = ''
    if not attr_list1:
        message += "\n- attr_list1 is empty"

    if attr_list1 and attr_list2:
        length1 = len(attr_list1)
        length2 = len(attr_list2)

        # Check list lengths
        message += '\n\nlist length...'
        if length1 != length2:
            message += (
                f"\n- The Amount of entries in attr_list1 ({length1}) does "
                f"not match the amount of attr_list2 ({length2}).")

        # Check name correspondence
        message += '\n\nname and order correspondence...'
        i = 0
        for attr1, attr2 in zip(attr_list1, attr_list2):
            if attr1 != attr2:
                message += (f"\n- attr number {i} from list 1 ({attr1}) does"
                            f"not match the same from list 2 ({attr2})")
            i += 1

        message += '\n\nname correspondence...'
        for attr1 in attr_list1:
            if attr1 not in attr_list2:
                message += f"\n- attr {attr1} has no equal among attr_list2"
        for attr2 in attr_list2:
            if attr2 not in attr_list1:
                message += f"\n- attr {attr2} has no equal among attr_list1."
    print(message)


def get_matching_items(list1: List[str], list2: List[str]) -> List[str]:
    """
    Get Matching items.

    Function that returns a list containing only existing items in both
    lists in the same order as list1
    """
    if not list1:
        raise ValueError("list1 is empty")

    if not list2:
        raise ValueError("list2 is empty")

    similar_list = []
    if list1 and list2:
        for item in list1:
            LOGGER.debug(f'{get_(3)}item: {item}')
            if item in list2:
                LOGGER.debug(f'{get_(4)}is in both lists!')
                similar_list.append(item)
        LOGGER.debug(f'similar_list: {similar_list}')

    return similar_list


def get_mismatching_items(list1: List[str],
                          list2: List[str]) -> Tuple[List[str], List[str]]:
    """
    Return mismatching items.

    Return two lists containing only mismatching items from the two input lists
    """
    if not list1:
        raise ValueError("list1 is empty")

    if not list2:
        raise ValueError("list2 is empty")

    mismatching_list1 = []
    for item in list1:
        if item not in list2:
            mismatching_list1.append(item)
    LOGGER.debug('mismatching_list1', mismatching_list1)

    mismatching_list2 = []
    for item in list2:
        if item not in list1:
            mismatching_list2.append(item)
    LOGGER.debug('mismatching_list2', mismatching_list2)

    return mismatching_list1, mismatching_list2


def get_index_dict(list1: List, list2: List) -> Dict[int, int]:
    """
    Return a remapping dict with corresponding indices between lists.
    Args:
        list1: e.g. ['0', '1', '2', '3', '4']
        list2: e.g. ['2', '0', '4', '3', '1']

    Returns:
        e.g. {0: 1, 1: 4, 2: 0, 3: 3, 4: 2}

    """
    assert len(list1) == len(list2)
    mismatches = [_ for _ in list1 if _ not in list2]
    if mismatches:
        raise ValueError(f'Expected same items, got {len(mismatches)} '
                         f'mismatches: {mismatches}.')
    reorder_dict = {}
    for index1, item1 in enumerate(list1):
        index2 = list2.index(item1)
        reorder_dict[index1] = index2
    return reorder_dict


def check_list_items_order(list1: List[Any],
                           list2: List[Any]) -> Tuple[List, List]:
    amount1 = len(list1)
    amount2 = len(list2)
    if amount1 != amount2:
        raise ValueError(f'Expected amount1: {amount1}, got amount2: '
                         f'{amount2}.')
    report = []
    errors = []
    for i, (item1, item2) in enumerate(zip(list1, list2)):
        if item1 == item2:
            report.append(f'{i} {item1} matches {item2}')
        else:
            message = f'{i} {item1} does not match {item2}'
            report.append(message)
            errors.append(message)

    if errors:
        print_list(report, 'report')
    return errors, report


def get_alt_items(mismatching_list1, mismatching_list2, search, replace):
    """
    Return a list containing only matching items.

    to mismatching_list1 from mismatching_list2 after search and replace
    """
    if not mismatching_list1:
        raise ValueError("mismatching_list1 is empty")

    if not mismatching_list2:
        raise ValueError("mismatching_list2 is empty")

    check_type(search, (list, tuple), search)
    check_type(replace, (list, tuple), replace)
    check_types(search, str, search)
    check_types(replace, str, replace)

    if mismatching_list1 and mismatching_list2:
        alt_items1 = []
        alt_items2 = []
        for item in mismatching_list1:
            if item in mismatching_list2:
                raise NameError(f"item {item} from mismatching_list1 already "
                                f"matches an item from mismatching_list2.")
            else:
                found = 0
                for src, rplc in zip(search, replace):
                    if found == 0:
                        alt_item = item.replace(src, rplc)
                        if alt_item in mismatching_list2:
                            found = 1
                            alt_items1.append(item)
                            alt_items2.append(alt_item)
                        else:
                            LOGGER.debug('No')
        return alt_items1, alt_items2


def extract_digits(input_str) -> List[str]:
    """Return a list containing every positive digit from the given string."""
    return [_ for _ in input_str if _.isdigit()]


def as_list(obj):
    if type(obj) in (tuple, list):
        return list(obj)
    return [obj]


# def print_list(input_list, label, indent=0):
#     """
#     print a list using LOGGER.info and indents for clarity
#     """
#     LOGGER.info('{}{}'.format(SPACE * (0 + indent), label))
#     for _ in input_list:
#         LOGGER.info('{}- {}'.format(SPACE * (1 + indent), _))


def get_length(input_value) -> int:
    """
    Args:
        input_value: input value that could either be an iterable or an int.

    Returns:
        An int corresponding to the length of input_value if it is an
        iterable, or the input_value itself if it is an int.
    """
    if isinstance(input_value, (list, tuple, set)):
        return len(input_value)
    elif type(input_value) is int:
        return input_value
    else:
        raise TypeError(f'Expected an input_value of type: '
                        f'{list, tuple, set, int}, got: {type(input_value)}.')


def check_lists_are_the_same_length(list1: List, list2: List):
    length1 = len(list1)
    length2 = len(list2)
    if not length1 == length2:
        raise ListSizeError(f"list1 ({length1}) and list2 ({length2}) have "
                            f"different lengths.")


def plural(input_value, plural_suffix: str=None,
           singular_suffix: str=None) -> str:
    """
    Args:
        input_value: input value that could either be an iterable or an int.
        plural_suffix: singular suffix. Default is ''.
        singular_suffix: plural suffix. Default is 's', but can sometimes be
        'es'.

    Returns:
        's' only if the input_value has a two or more length
    """
    if plural_suffix is None:
        plural_suffix = 's'

    if singular_suffix is None:
        singular_suffix = ''

    check_type(plural_suffix, str, 'plural_suffix')
    check_type(singular_suffix, str, 'singular_suffix')

    return plural_suffix if get_length(input_value) > 1 else singular_suffix


def get_label(input_list: list, list_name: str):
    # tweak to avoid having several plurals
    if list_name.endswith('s'):
        return list_name
    else:
        return f'{list_name}{plural(input_list)}'


def print_list(input_list: list, list_name: str, indent: int=0):
    """
    print a list using LOGGER.info and indents for clarity
    """
    label = get_label(input_list, list_name)
    LOGGER.info(f'{get_(indent)}- {len(input_list)} {label}:')
    for item in input_list:
        LOGGER.info(f'{get_(indent + 1)}- {item}')


def is_empty_list_of_lists(lst: list) -> bool:
    """
    Function to check if a list of lists is empty
    Args:
        lst:

    Returns:

    """
    return all(not sub_lst for sub_lst in lst)


def get_list_as_string(items: Union[List[str], Tuple[str]]):
    """
    Args:
        items: list of items

    Returns:
        str made of every item from the items list, separated by a \n.
    """
    return str('\n'.join([_ for _ in items]))


def list_to_tuples(input_list: list) -> list:
    """
    Convert a list of even length into a list of tuples, where each tuple
    contains consecutive elements from the original list.

    Parameters:
    input_list (list): A list containing an even number of elements.

    Returns:
    list: A list of tuples, where each tuple contains two consecutive elements
          from the input list.

    Raises:
    ValueError: If the input list contains an odd number of elements.

    Example:
    >>> list_to_tuples([1, 2, 3, 4, 5, 6])
    [(1, 2), (3, 4), (5, 6)]
    """
    # Check if the input list length is even
    if len(input_list) % 2 != 0:
        raise ValueError('The input list must contain an even number of '
                         'elements')

    # Slice the list into two lists
    list1 = input_list[::2]  # Elements at even indices
    list2 = input_list[1::2]  # Elements at odd indices

    # Use zip to pair elements from the two lists
    return list(zip(list1, list2))
