from smks_core.maya.naming_conventions.naming_convention import NamingConvention
from .supamonks import Supamonks
from .rabbids import Rabbids
from .karlab import Karlab
from smks_core.maya.naming_conventions.rigging_node_types import RiggingNodeTypes


SUPAMONKS_NAMING_CONVENTION = Supamonks()
RABBIDS_NAMING_CONVENTION = Rabbids()
KARLAB_NAMING_CONVENTION = Karlab()


DEFAULT_NAMING_CONVENTION = SUPAMONKS_NAMING_CONVENTION
DEFAULT_WHEEL_BLEND_ATTR_NAME = DEFAULT_NAMING_CONVENTION.get_attr_name('roll')
DEFAULT_NAMING_CONVENTION_NAME = DEFAULT_NAMING_CONVENTION.name
DEFAULT_SKIN_PROXY_SUFFIX = DEFAULT_NAMING_CONVENTION.types.get(
    RiggingNodeTypes.SKIN_PROXY)


def get_sides():
    return DEFAULT_NAMING_CONVENTION.valid_sides


def get_conventions():
    """
    :return: naming convention instances
    :rtype: tuple
    """
    return (SUPAMONKS_NAMING_CONVENTION,
            RABBIDS_NAMING_CONVENTION,
            KARLAB_NAMING_CONVENTION)
    # return NAMING_CONVENTION_MANAGER.get_conventions()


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


def get_convention_types():
    """
    :return: naming convention types.
    :rtype: list
    """
    return tuple(type(_) for _ in get_conventions())
    # return NAMING_CONVENTION_MANAGER.get_convention_names()


def get_convention_names_types():
    """
    :return: aggregated list of names and types tuples
    :rtype: list
    """
    convention_names = get_convention_names()
    convention_types = get_convention_types()
    if len(convention_names) != len(convention_types):
        raise IndexError(
            'Amounts of convention_names ({}) and convention_types ({}) do not'
            ' match.'.format(len(convention_names), len(convention_types)))
    return list(zip(convention_names, convention_types))


def get_convention_name_dict():
    """
    :return: a dict that allows to find naming_convention name from type
    :rtype: dict
    """
    convention_name_dict = {}
    for conv_name, conv_type in get_convention_names_types():
        convention_name_dict[conv_type] = conv_name
    return convention_name_dict


def get_convention_index(input_naming_convention):
    return get_conventions().index(input_naming_convention)


def check_convention(input_naming_convention):
    """
    :param input_naming_convention: Naming Convention instance
    :return: True if given naming_convention is a valid naming convention
    :rtype: bool
    """
    if not isinstance(input_naming_convention, NamingConvention):
        raise TypeError(f'{input_naming_convention}naming_convention '
                        f'{NamingConvention.name} is not of a valid type.\n'
                        f'Please use a naming convention that inherits from '
                        f'class:\n{NamingConvention}.')
    return True


GLM_SUFFIX = 'glm'
LENGTH_PUPPET_NAMESPACE = 'length_puppet'
LENGTH_PUPPET_REF_NODE = f'{LENGTH_PUPPET_NAMESPACE}RN'
