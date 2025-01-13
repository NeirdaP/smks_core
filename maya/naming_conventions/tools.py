from typing import Tuple, Dict, List, Type

from smks_core.logging import LOGGER
from smks_core.maya.naming_conventions.constants import (
    SUPAMONKS_NAMING_CONVENTION, RABBIDS_NAMING_CONVENTION,
    KARLAB_NAMING_CONVENTION, DEFAULT_NAMING_CONVENTION)
from smks_core.maya.naming_conventions.naming_convention import (
    NamingConvention)
from smks_core.maya.naming_conventions.sides import (get_mirror_side_name,
                                                     SideName, MIRROR_SIDES)
from smks_core.python.object_types import check_type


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


def get_conventions() -> List[NamingConvention]:
    """

    Returns:
        Tuple of naming convention singletons.

    """
    return [SUPAMONKS_NAMING_CONVENTION, RABBIDS_NAMING_CONVENTION,
            KARLAB_NAMING_CONVENTION]


def get_convention(convention_name: str) -> NamingConvention:
    """
    Args:
        convention_name (str): Name of a declared naming convention class

    Returns:
        NamingConvention instance
    """
    check_type(convention_name, str, 'convention_name')
    naming_conventions = {'Default': SUPAMONKS_NAMING_CONVENTION,
                          'Supamonks': SUPAMONKS_NAMING_CONVENTION,
                          'Rabbids': RABBIDS_NAMING_CONVENTION,
                          'Karlab': KARLAB_NAMING_CONVENTION}
    convention = naming_conventions.get(convention_name)
    if convention is None:
        raise NameError(f'Unable to get a proper naming convention from name '
                        f'{convention_name}')
    return convention


def get_convention_names() -> List[str]:
    """
    Returns:
        List of NamingConvention names.
    """
    return [_.name for _ in get_conventions()]


def get_convention_types() -> List[Type[NamingConvention]]:
    """
    Returns:
        Tuple of naming convention types
    """
    return [type(_) for _ in get_conventions()]


def get_convention_names_types() -> List[Tuple[str, Type[NamingConvention]]]:
    """
    Returns:
        A list of tuples for each NamingConvention, that includes name and type
    """
    convention_names = get_convention_names()
    convention_types = get_convention_types()
    if len(convention_names) != len(convention_types):
        raise IndexError(f'Amounts of convention_names '
                         f'({len(convention_names)}) and convention_types '
                         f'({len(convention_types)}) do not match.')
    return list(zip(convention_names, convention_types))


def get_convention_name_dict() -> Dict[Type[NamingConvention], str]:
    """
    Returns:
        dict that allows to find naming_convention name from type
    """
    convention_name_dict = {}
    for conv_name, conv_type in get_convention_names_types():
        convention_name_dict[conv_type] = conv_name
    return convention_name_dict


def get_convention_index(input_naming_convention: NamingConvention) -> int:
    """
    Args:
        input_naming_convention:

    Returns:
        Index of the naming convention
    """
    return get_conventions().index(input_naming_convention)
