from typing import Type

from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.smks_utils.logging.utils import get_
from smks_core.src.maya.naming_conventions.constants import (
    SUPAMONKS_NAMING_CONVENTION, RABBIDS_NAMING_CONVENTION,
    KARLAB_NAMING_CONVENTION)

from smks_core.src.maya.naming_conventions.enums import (
    NamingConventionInstance, NamingConventionName)
from smks_core.src.maya.naming_conventions.maya_naming_convention import \
    MayaNamingConvention
from smks_core.src.smks_utils.python.object_types import check_type


def check_convention(item: MayaNamingConvention) -> bool:
    """
    Args:
        item: NamingConvention instance.

    Returns:
        True if given naming_convention is a valid naming convention.

    Raises:
        TypeError: if given input_naming_convention is not a NamingConvention.
    """
    if not isinstance(item, MayaNamingConvention):
        raise TypeError(f'{item}naming_convention {MayaNamingConvention.name} is '
                        f'not of a valid type.\nPlease use a naming '
                        f'convention that inherits from class:\n'
                        f'{MayaNamingConvention}.')
    return True


def get_conventions() -> list[MayaNamingConvention]:
    """

    Returns:
        Tuple of naming convention singletons.

    """
    return [_.value for _ in NamingConventionInstance]


def get_convention(convention_name: str) -> MayaNamingConvention:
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


def get_convention_names() -> list[str]:
    """
    Returns:
        List of NamingConvention names.
    """
    return [_.value for _ in NamingConventionName]


def get_convention_types() -> list[Type[MayaNamingConvention]]:
    """
    Returns:
        Tuple of naming convention rigging
    """
    return [type(_) for _ in get_conventions()]


def get_convention_names_types() -> list[tuple[str, Type[MayaNamingConvention]]]:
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


def get_convention_name_dict() -> dict[Type[MayaNamingConvention], str]:
    """
    Returns:
        dict that allows to find naming_convention name from type
    """
    convention_name_dict = {}
    for conv_name, conv_type in get_convention_names_types():
        convention_name_dict[conv_type] = conv_name
    return convention_name_dict


def get_convention_index(input_naming_convention: MayaNamingConvention) -> int:
    """
    Args:
        input_naming_convention:

    Returns:
        Index of the naming convention
    """
    return get_conventions().index(input_naming_convention)


def get_core_name_for_i_in_list(i: int, core_names: list):
    """
    Returns a core name based on the index and list of core names.

    Parameters:
    i (int): Index for the core name.
    core_names (list of str): List of core names.

    Returns:
    str or None: Core name or None if the list is empty.

    - If core_names is empty, returns None.
    - If core_names has one item, appends i to it.
    - Otherwise, returns the core name at index i.

    Logs the core name using LOGGER.
    """
    LOGGER.info(f'Getting core_name from i: {i} and core_names: {core_names}')
    if not core_names:
        core_name = None
    elif len(core_names) == 1:
        core_name = f'{core_names[0]}{i}'
    else:
        core_name = core_names[i]
    LOGGER.info(f'{get_(1)}returning core_name: {core_name}')
    return core_name
