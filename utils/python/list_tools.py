"""List Tools Module."""
import ast

from smks_core.logging import LOGGER, SPACE
from smks_core.utils.python.json_tools import get_ast_valid_string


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
                "\n- The Amount of entries in attr_list1 ({})"
                " doesn't match the aount of attr_list2 ({})."
                .format(length1, length2)
            )

        # Check name correspondence
        message += '\n\nname and order correspondence...'
        i = 0
        for attr1, attr2 in zip(attr_list1, attr_list2):
            if attr1 != attr2:
                message += (
                    "\n- attr number {} from list 1 ({}) "
                    "doesn't match the same from list 2 ({})"
                    .format(i, attr1, attr2)
                )
            i += 1

        message += '\n\nname correspondence...'
        for attr1 in attr_list1:
            if attr1 not in attr_list2:
                message += (
                    "\n- attr {} has no equal among attr_list2 "
                    .format(attr1)
                )
        for attr2 in attr_list2:
            if attr2 not in attr_list1:
                message += (
                    "\n- attr {} has no equal among attr_list1 "
                    .format(attr2)
                )
    print(message)


def get_matching_items(list1, list2):
    """
    Get Matching items.

    Function that returns a list containing only existing items in both
    lists in the same order as list1
    """
    if not list1:
        raise NameError("list1 is empty")

    if not list2:
        raise NameError("list2 is empty")

    similar_list = []
    if list1 and list2:
        for item in list1:
            LOGGER.debug('{}item: {}'.format('   ' * 3, item))
            if item in list2:
                LOGGER.debug('{}is in both lists!'.format('   ' * 4))
                similar_list.append(item)
        LOGGER.debug('similar_list: {}'.format(similar_list))

    return similar_list


def get_mismatching_items(list1, list2):
    """
    Return mismatching items.

    Return two lists containing only mismatching items from the two input lists
    """
    if not list1:
        raise NameError("list1 is empty")

    if not list2:
        raise NameError("list2 is empty")

    if list1 and list2:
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


def get_alt_items(mismatching_list1, mismatching_list2, search, replace):
    """
    Return a list containing only matching items.

    to mismatching_list1 from mismatching_list2 after search and replace
    """
    LOGGER.debug('mismatching_list1: {}'.format(mismatching_list1))
    LOGGER.debug('mismatching_list2: {}'.format(mismatching_list2))
    LOGGER.debug('search: {}'.format(search))
    LOGGER.debug('replace: {}'.format(replace))

    if not mismatching_list1:
        raise NameError("mismatching_list1 is empty")

    if not mismatching_list2:
        raise NameError("mismatching_list2 is empty")

    if mismatching_list1 and mismatching_list2:
        LOGGER.debug('mismatching_list1', mismatching_list1)
        LOGGER.debug('mismatching_list2', mismatching_list2)

        alt_items1 = []
        alt_items2 = []
        for item in mismatching_list1:
            LOGGER.debug("item: '{}'...".format(item))
            if item in mismatching_list2:
                raise NameError(
                    "item {} from mismatching_list1 already matches "
                    "an item from mismatching_list2."
                    .format(item)
                )
            else:
                found = 0
                for src, rplc in zip(search, replace):
                    if found == 0:
                        alt_item = item.replace(src, rplc)
                        LOGGER.debug(
                            "Checking if alt_item '{}' exists..."
                            .format(alt_item))
                        if alt_item in mismatching_list2:
                            found = 1
                            LOGGER.debug("Found: '{}' ".format(alt_item))
                            alt_items1.append(item)
                            alt_items2.append(alt_item)
                        else:
                            LOGGER.debug('No')

        LOGGER.debug('alt_items1', alt_items1)
        LOGGER.debug('alt_items2', alt_items2)

        LOGGER.debug(
            'After mismatching list, only following attribute couples can be '
            'identified:')
        for alt_item1, alt_item2 in zip(alt_items1, alt_items2):
            LOGGER.debug('    {}  <->  {}'.format(alt_item1, alt_item2))
        return alt_items1, alt_items2


def extract_digits(input_str):
    """Return a list constaining every positive digit from the given string."""
    return [_ for _ in input_str if _.isdigit()]


# def print_list(input_list, label, indent=0):
#     """
#     print a list using LOGGER.info and indents for clarity
#     """
#     LOGGER.info('{}{}'.format(SPACE * (0 + indent), label))
#     for _ in input_list:
#         LOGGER.info('{}- {}'.format(SPACE * (1 + indent), _))


def print_list(input_list, list_name, indent=0):
    """
    print a list using LOGGER.info and indents for clarity
    """
    LOGGER.info(
        '{0}- {1} {2}{3}: {4}'.format(
            SPACE * indent,
            len(input_list),
            list_name,
            's' * (len(input_list) > 1),
            input_list
        )
    )


def as_list(obj):
    if type(obj) in (tuple, list):
        return list(obj)
    return [obj]


def plural(input_list):
    """
        :return: 's' only if input_list has a two or more length
        :rtype: str
        """
    if type(input_list) not in (list, tuple):
        raise TypeError(
            'input_list should either be of type {} or {}, got {}'.format(
                list, tuple, type(input_list)))
    return 's' * (len(input_list) > 1)


def string_as_list(string_input):
    assert isinstance(string_input, str), (f'Expected an input string of type '
                                          f'str, got: {type(string_input)}.')
    assert string_input, (f'Expected a non empty string input, got: '
                          f'{string_input}')
    valid_start = any([string_input.startswith(_) for _ in '[('])
    assert valid_start, (f'Expected a string_input starting with either [ or ('
                         f', got: {string_input}.')
    valid_end = any([string_input.endswith(_) for _ in '])'])
    assert valid_end, (f'Expected a string_input ending with either ] or ), '
                       f'got: {string_input}.')
    clean_string = get_ast_valid_string(string_input)
    try:
        return ast.literal_eval(clean_string)
    except Exception as e:
        LOGGER.error(e)
        raise


def is_empty_list_of_lists(lst):
    """
    Function to check if a list of lists is empty
    Args:
        lst:

    Returns:

    """
    return all(not sub_lst for sub_lst in lst)
