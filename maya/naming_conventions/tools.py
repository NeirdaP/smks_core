from typing import Tuple, Dict

from smks_core.maya.naming_conventions.constants import (
    SUPAMONKS_NAMING_CONVENTION, RABBIDS_NAMING_CONVENTION,
    KARLAB_NAMING_CONVENTION)
from smks_core.maya.naming_conventions.naming_convention import (
    NamingConvention)


def check_convention(item: NamingConvention) -> bool:
    """

    Args:
        item: NamingConvention instance.

    Returns:
        True if given naming_convention is a valid naming convention.

    Raises:
        TypeError: if given input_naming_convention is not a NamingConvention.
    """
    if not isinstance(item, NamingConvention):
        raise TypeError(f'{item}naming_convention {NamingConvention.name} is '
                        f'not of a valid type.\nPlease use a naming '
                        f'convention that inherits from class:\n'
                        f'{NamingConvention}.')
    return True


def get_conventions() -> Tuple[NamingConvention]:
    """

    Returns:
        Tuple of naming convention singletons.

    """
    return (SUPAMONKS_NAMING_CONVENTION, RABBIDS_NAMING_CONVENTION,
            KARLAB_NAMING_CONVENTION)


def get_convention(convention_name):
    """

    Args:
        convention_name (str): Name of a declared naming convention class

    Returns (NamingConvention):

    """
    assert isinstance(convention_name, str), ('Expected convention_name of '
                                              'type str, got '
                                              f'{type(convention_name)}.')
    naming_conventions = {'Default': SUPAMONKS_NAMING_CONVENTION,
                          'Supamonks': SUPAMONKS_NAMING_CONVENTION,
                          'Rabbids': RABBIDS_NAMING_CONVENTION,
                          'Karlab': KARLAB_NAMING_CONVENTION}
    convention = naming_conventions.get(convention_name)
    if convention is None:
        raise NameError(f'Unable to get a proper naming convention from name '
                        f'{convention_name}')
    return convention
    # return NAMING_CONVENTION_MANAGER.get_convention(convention_name)


def get_convention_names():
    """
    :return: naming convention names.
    :rtype: list
    """
    return tuple(_.name for _ in get_conventions())
    # return NAMING_CONVENTION_MANAGER.get_convention_names()


def get_convention_types() -> Tuple[NamingConvention]:
    """
    Returns:
        Tuple of naming convention types
    """
    return tuple(type(_) for _ in get_conventions())


def get_convention_names_types():
    """
    :return: aggregated list of names and types tuples
    :rtype: list
    """
    convention_names = get_convention_names()
    convention_types = get_convention_types()
    if len(convention_names) != len(convention_types):
        raise IndexError(f'Amounts of convention_names '
                         f'({len(convention_names)}) and convention_types '
                         f'({len(convention_types)}) do not match.')
    return list(zip(convention_names, convention_types))


def get_convention_name_dict() -> Dict:
    """
    Returns:
        dict that allows to find naming_convention name from type
    """
    convention_name_dict = {}
    for conv_name, conv_type in get_convention_names_types():
        convention_name_dict[conv_type] = conv_name
    return convention_name_dict


def get_convention_index(input_naming_convention) -> int:
    """
    Args:
        input_naming_convention:

    Returns:
        Index of the naming convention
    """
    return get_conventions().index(input_naming_convention)
