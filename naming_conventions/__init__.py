

# class NamingConventionsManager(object):

#     _conventions = dict()

#     @classmethod
#     def register_convention(cls, convention_class):
#         """
#         :param type[NamingConvention] convention_class: NamingConvention class
#          to register
#         """
#         cls._conventions[convention_class.NAME] = convention_class
#         return convention_class

#     @classmethod
#     def get_conventions(cls):
#         return cls._conventions

#     @classmethod
#     def get_convention(cls, convention_name):
#         return cls._conventions[convention_name]()

#     @classmethod
#     def get_convention_names(cls):
#         """
#         :return: naming convention names.
#         :rtype: list
#         """
#         return tuple(_.name for _ in cls.get_conventions())

#     @classmethod
#     def get_convention_types(cls):
#         """
#         :return: naming convention types.
#         :rtype: list
#         """
#         return tuple(type(_) for _ in cls.get_conventions())


# NAMING_CONVENTION_MANAGER = NamingConventionsManager()
# SUPAMONKS_NAMING_CONVENTION = NAMING_CONVENTION_MANAGER.get_convention(
#     'Supamonks')
# RABBIDS_NAMING_CONVENTION = NAMING_CONVENTION_MANAGER.get_convention('Rabbids')

from ._abstract_naming_convention import _AbstractNamingConvention
from .supamonks import Supamonks
from .rabbids import Rabbids
from .karlab import Karlab
from six import string_types

SUPAMONKS_NAMING_CONVENTION = Supamonks()
RABBIDS_NAMING_CONVENTION = Rabbids()
KARLAB_NAMING_CONVENTION = Karlab()

SPACE = ' ' * 4

DEFAULT_NAMING_CONVENTION = SUPAMONKS_NAMING_CONVENTION
DEFAULT_WHEEL_BLEND_ATTR_NAME = DEFAULT_NAMING_CONVENTION.get_attr_name('roll')
DEFAULT_NAMING_CONVENTION_NAME = DEFAULT_NAMING_CONVENTION.name


class NamingConventionTypeError(Exception):
    def __init__(self, message):
        super(NamingConventionTypeError, self).__init__(message)


def get_sides():
    return DEFAULT_NAMING_CONVENTION.valid_sides


def get_conventions():
    """
    :return: naming convention instances
    :rtype: tuple
    """
    return (
        SUPAMONKS_NAMING_CONVENTION,
        RABBIDS_NAMING_CONVENTION,
        KARLAB_NAMING_CONVENTION,
    )
    # return NAMING_CONVENTION_MANAGER.get_conventions()


def get_convention(convention_name):
    """
    :return: naming_convention instance
    :rtype:
    """
    if not isinstance(convention_name, string_types):
        raise TypeError('Expected convention_name of type str, '
                        'got {}'.format(type(convention_name)))
    naming_conventions = {
        'Default': SUPAMONKS_NAMING_CONVENTION,
        'Supamonks': SUPAMONKS_NAMING_CONVENTION,
        'Rabbids': RABBIDS_NAMING_CONVENTION,
        'Karlab': KARLAB_NAMING_CONVENTION,
    }
    naming_convention = naming_conventions.get(convention_name)
    if naming_convention is None:
        raise NameError(
            'Unable to get a proper naming convention from name {}'.format(
                convention_name))
    return naming_convention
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


def get_convention_name(naming_convention):
    return naming_convention.name


def get_convention_index(naming_convention):
    return get_conventions().index(naming_convention)


def get_convention_type_dict():
    """
    :return: a dict that allows to find naming_convention type from name
    :rtype: dict
    """
    convention_type_dict = {}
    for conv_name, conv_type in get_convention_names_types():
        convention_type_dict[conv_name] = conv_type
    return convention_type_dict


def check_convention(naming_convention):
    """
    :param naming_convention: Naming Convention instance
    :return: True if given naming_convention is a valid naming convention
    :rtype: bool
    """
    # print('Checking naming_convention: {}...'.format(
    #     naming_convention))
    # print('{}type(naming_convention): {}'.format(
    #     SPACE, type(naming_convention)))
    # print(
    #     '{}isinstance(naming_convention, NamingConvention): {}'
    #     .format(SPACE, isinstance(naming_convention, NamingConvention)))
    if not isinstance(naming_convention, _AbstractNamingConvention):
        raise TypeError(
            '{}naming_convention {} is not of a valid type.\n'
            'Please use a naming convention that inherits from class:\n{}'
            .format(
                naming_convention, _AbstractNamingConvention.name, _AbstractNamingConvention))
    return True
