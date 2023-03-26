import os
from collections import OrderedDict
import json
import sys
import pprint
from smks_core.logging import LOGGER
from . import exceptions


# by Mirec Miskuf
def _byteify(data, ignore_dicts=False):
    """
    convert any decoded JSON object from using unicode strings to UTF-8-encoded
     byte strings
    :return: encoded byte strings
    :rtype: str, list or dict
    """
    if sys.version.startswith('2'):
        # if this is a unicode string, return its string representation
        if isinstance(data, str):
            LOGGER.debug('repr data:' + repr(data))
            output = data.encode('utf-8')
            LOGGER.debug('output:' + output)
            return output

    # if this is a list of values, return list of byteified values
    if isinstance(data, list):
        return [_byteify(item, ignore_dicts=True) for item in data]
    # if this is a dictionary, return dictionary of byteified keys and values
    # but only if we haven't already byteified it
    if isinstance(data, dict) and not ignore_dicts:
        return {
            _byteify(
                key, ignore_dicts=True): _byteify(value, ignore_dicts=True)
            for key, value in iter(list(data.items()))}
    # if it's anything else, return it in its original form
    return data


def json_load_byteified(file_handle):
    try:
        json_content = json.load(file_handle, object_hook=_byteify)
    except ValueError:
        LOGGER.error(file_handle)
        raise exceptions.FileTypeError(
            'Given file\n{}\ndoest not appear to be a proper Json file.'
            .format(file_handle))
    return _byteify(json_content, ignore_dicts=True)


def json_loads_byteified(json_text):
    return _byteify(
        json.loads(json_text, object_hook=_byteify), ignore_dicts=True)


def get_ordered_dict_from_file(json_file_path):
    """
    file path
    :param json_file_path:
    :type json_file_path:
    :return:
    :rtype:
    """
    import json
    from collections import OrderedDict

    # Open the JSON file
    with open(json_file_path, 'r') as f:
        # Load the JSON data and decode it as an OrderedDict
        ordered_dict = json.load(f, object_pairs_hook=OrderedDict)

    # Print the OrderedDict
    LOGGER.info(f'ordered_dict: {ordered_dict}')
    return ordered_dict


def get_dict_from_file(json_file_path, keywords_as_str=True):
    """Function that returns a dict from a given json_file_path."""
    debug = False

    if not os.path.isfile(json_file_path):
        raise NameError(
            "json_file_path '{}' does not exist.".format(json_file_path))

    json_dictionnary = {}
    with open(json_file_path) as source_file:
        json_dictionnary = json_load_byteified(source_file)
        LOGGER.debug('')
        LOGGER.debug('json_content:')
        if debug:
            pprint.pprint(json_dictionnary)
    return json_dictionnary


def get_key_value_fom_file(json_file_path, key, warning=True):
    json_dictionnary = get_dict_from_file(json_file_path)
    LOGGER.setLevel(LOGGER.INFO)

    if key not in json_dictionnary and warning:
        LOGGER.warning(
            "Queried key '{}' doesn't exist in the given file.".format(key))

    value = json_dictionnary.get(key, None)
    return value


def write_file(data_dict, json_file_path, progress_callback=None):
    """
    :param data_dict: Python dictionnary to write as a json file (dict)
    :param json_file_path: path to write the json file at
    :param progress_callback: callback to interact with the progress bar
    (optionnal)
    """
    LOGGER.debug('')

    if not isinstance(data_dict, dict):
        LOGGER.error('data_dict:')
        pprint.pprint(data_dict)
        raise TypeError('Expected a data_dict of type dict, got: {}'.format(
            type(data_dict)))

    LOGGER.debug('data_dict:')
    for key, value in list(data_dict.items()):
        LOGGER.debug("\t%s=%s" % (key, value))

    LOGGER.debug('json_file_path: {}'.format(json_file_path))

    if progress_callback:
        sub_chunk = 1000
        progress_step = sub_chunk / 2
        progress = progress_callback(query='progress')

    # progress step 1 ---------------------------------------------------------
    pprint.pprint(data_dict)
    json_content = json.dumps(
        data_dict,
        sort_keys=True,
        indent=4,
        separators=(',', ': '))

    LOGGER.debug('json_content:')
    # if LOGGER.getEffectiveLevel() == LOGGER.DEBUG:
    #     pprint.pprint(json_content)

    if progress_callback:
        progress += progress_step
        progress_callback(progress=progress)

    # progress step 2 (Write file) --------------------------------------------
    writing_type = 2
    LOGGER.debug('Writing file (writing type {})...'.format(writing_type))

    if writing_type == 1:
        with open(json_file_path, 'w') as destination_file:
            json.dump(json_content, destination_file)
    elif writing_type == 2:
        destination_file = open(json_file_path, 'w')
        destination_file.write(json_content)
        destination_file.close()

    LOGGER.info('Successfully saved to: {}'.format(json_file_path))

    if progress_callback:
        progress += progress_step
        progress_callback(progress=progress)

    return True


def clean_dict(input_dict):
    LOGGER.info('cleaning input_dict...')
    json_content = json.dumps(
        input_dict,
        sort_keys=True,
        indent=4,
        separators=(',', ': '))

    output_dict = json_loads_byteified(json_content)
    pprint.pprint(output_dict)

    return output_dict
