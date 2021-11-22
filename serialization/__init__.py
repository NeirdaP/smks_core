from smks_core.utils.python import dict_tools
from smks_core.logging import LOGGER


def serialize_dict(input_dict):
    """
    :param input_dict: python dict to convert into a string (unicode)
    :return: unicode representation of given input_dict
    :rtype: unicode
    """
    output_string = dict_tools.dict_as_string(input_dict)
    LOGGER.debug('output_string: {}'.format(output_string))
    return output_string


def unserialize_dict(input_string):
    """
    :param input_string: python string to convert into a dict
    :return: dict interpretation of given input_string
    :rtype: dict
    """
    output_dict = dict_tools.string_as_dict(input_string)
    LOGGER.debug('output_dict: {}'.format(output_dict))
    return output_dict
