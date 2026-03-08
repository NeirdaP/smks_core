import os
from json import load, loads, dump, dumps
import sys
from pathlib import Path
from typing import Any, Callable
from collections import OrderedDict

from .exceptions import FileFormatError


# region Public Functions
def get_ordered_dict_from_file(json_file_path: Path) -> OrderedDict:
    """
    Return the content of a json file as an Ordered dict.
    Args:
        json_file_path: file path to a json file.

    Returns:
        json file data decoded as an OrderedDict.

    """
    # Open the JSON file
    with open(json_file_path, 'r') as f:
        # Load the JSON data and decode it as an OrderedDict
        ordered_dict = load(f, object_pairs_hook=OrderedDict)
    return ordered_dict


def get_json_content(json_file_path: Path) -> Any:
    """
    Args:
        json_file_path: path to the json file.

    Returns: content of the json file.
    """
    if not os.path.isfile(json_file_path):
        raise FileNotFoundError(f"json_file_path '{json_file_path}' does "
                                   f"not exist.")
    with open(json_file_path) as source_file:
        return _json_load_byteified(source_file)


def get_key_value_fom_file(json_file_path: Path, key: str):
    json_content = get_json_content(json_file_path)
    assert isinstance(json_content, dict), ('Expected a dict typed content, '
                                            f'got: {json_content}')
    return json_content[key]


def write_json_file(data_dict: Any, json_file_path: Path,
                    progress_callback: Callable=None) -> Path:
    """

    Args:
        data_dict: data to write as json.
        json_file_path: file path to the file to write.
        progress_callback: optional progress callback to display the progress.

    Returns:

    """

    if progress_callback:
        sub_chunk = 1000
        progress_step = sub_chunk / 2
        progress = progress_callback(query='progress')

    # progress step 1 ---------------------------------------------------------
    # pprint.pprint(data_dict)
    json_content = dumps(data_dict, sort_keys=True, indent=4,
                         separators=(',', ': '))
    if progress_callback:
        progress += progress_step
        progress_callback(progress=progress)

    # progress step 2 (Write file) --------------------------------------------
    writing_type = 2

    if writing_type == 1:
        with open(json_file_path, 'w') as destination_file:
            dump(json_content, destination_file)
    elif writing_type == 2:
        destination_file = open(json_file_path, 'w')
        destination_file.write(json_content)
        destination_file.close()

    if progress_callback:
        progress += progress_step
        progress_callback(progress=progress)

    return json_file_path


def clean_dict(input_dict):
    json_content = dumps(input_dict, sort_keys=True, indent=4,
                              separators=(',', ': '))
    output_dict = _json_loads_byteified(json_content)
    return output_dict
# endregion

# region Private Functions
def _byteify(data, ignore_dicts=False):
    """
    convert any decoded JSON object from using unicode strings to UTF-8-encoded
     byte strings
    by Mirec Miskuf
    :return: encoded byte strings
    :rtype: str, list or dict
    """
    if sys.version.startswith('2'):
        # if this is a unicode string, return its string representation
        if isinstance(data, str):
            output = data.encode('utf-8')
            return output

    # if this is a list of values, return list of byteified values
    if isinstance(data, list):
        return [_byteify(item, ignore_dicts=True) for item in data]
    # if this is a dictionary, return dictionary of byteified keys and values
    # but only if we haven't already byteified it
    if isinstance(data, dict) and not ignore_dicts:
        return {_byteify(key, ignore_dicts=True): _byteify(value,
                                                           ignore_dicts=True)
                for key, value in iter(list(data.items()))}
    # if it's anything else, return it in its original form
    return data

def _json_load_byteified(file_handle):
    try:
        json_content = load(file_handle, object_hook=_byteify)

    except ValueError:
        print(f'{file_handle=}')
        raise FileFormatError(f'Given file\n{file_handle}\ndoes not appear to '
                              f'be a proper Json file.')
    return _byteify(json_content, ignore_dicts=True)

def _json_loads_byteified(json_text):
    return _byteify(loads(json_text, object_hook=_byteify), ignore_dicts=True)
# endregion
