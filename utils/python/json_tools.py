import os
import json
import pprint
import logging


# print '(module) {}'.format(__name__)


# by Mirec Miskuf
def _byteify(data, ignore_dicts=False):
    # if this is a unicode string, return its string representation
    if isinstance(data, unicode):
        return data.encode('utf-8')
    # if this is a list of values, return list of byteified values
    if isinstance(data, list):
        return [_byteify(item, ignore_dicts=True) for item in data]
    # if this is a dictionary, return dictionary of byteified keys and values
    # but only if we haven't already byteified it
    if isinstance(data, dict) and not ignore_dicts:
        return {
            _byteify(
                key, ignore_dicts=True): _byteify(value, ignore_dicts=True)
            for key, value in data.iteritems()
        }
    # if it's anything else, return it in its original form
    return data


def json_load_byteified(file_handle):
    # print('json:')
    # print(json)
    # print('json.load:')
    # print(json.load)
    return _byteify(
        json.load(file_handle, object_hook=_byteify), ignore_dicts=True)


def json_loads_byteified(json_text):
    return _byteify(
        json.loads(json_text, object_hook=_byteify),
        ignore_dicts=True
    )


def get_dict_from_file(json_file_path, keywords_as_str=True):
    """Function that returns a dict from a given json_file_path."""
    debug = False

    if not os.path.isfile(json_file_path):
        raise NameError(
            "json_file_path '{}' does not exist.".format(json_file_path))

    # json_file = open(json_file_path, 'r')
    # json_content = json_file.read()
    # json_dictionnary = json.loads(json_content)
    # return json_dictionnary

    json_dictionnary = {}
    with open(json_file_path) as source_file:
        json_dictionnary = json_load_byteified(source_file)
        logging.debug('')
        logging.debug('anim_data:')
        if debug:
            pprint.pprint(json_dictionnary)
        # return json_dictionnary
    return json_dictionnary

    # with open(source_file_path) as source_file:
    #         anim_data = json.load(source_file)
    #         dg.dPrint(3, debug, '')
    #         dg.dPrint(3, debug, 'anim_data:')
    #         if debug:
    #             pprint.pprint(anim_data)
    #         return anim_data


def get_key_value_fom_file(json_file_path, key, warning=True):
    json_dictionnary = get_dict_from_file(json_file_path)
    logging.setLevel(logging.INFO)

    if key not in json_dictionnary and warning:
        logging.warning(
            "Queried key '{}' doesn't exist in the given file."
            .format(key))

    value = json_dictionnary.get(key, None)
    return value


def write_file(data_dict, json_file_path, progress_callback=None):
    logging.debug('')

    logging.debug('data_dict:')
    for key, value in data_dict.items():
        logging.debug("\t%s=%s" % (key, value))

    logging.debug('json_file_path: {}'.format(json_file_path))

    if progress_callback:
        sub_chunk = 1000
        progress_step = sub_chunk / 2
        progress = progress_callback(query='progress')

    # progress step 1 ---------------------------------------------------------
    json_content = json.dumps(
        data_dict,
        sort_keys=True,
        indent=4,
        separators=(',', ': '))

    logging.debug('json_content:')
    # if logging.getEffectiveLevel() == logging.DEBUG:
    #     pprint.pprint(json_content)

    if progress_callback:
        progress += progress_step
        progress_callback(progress=progress)

    # progress step 2 (Write file) --------------------------------------------
    writing_type = 2
    logging.debug('Writing file (writing type {})...'.format(writing_type))

    if writing_type == 1:
        with open(json_file_path, 'w') as destination_file:
            json.dump(json_content, destination_file)
    elif writing_type == 2:
        destination_file = open(json_file_path, 'w')
        destination_file.write(json_content)
        destination_file.close()

    logging.debug('Saved to: {}'.format(json_file_path))

    if progress_callback:
        progress += progress_step
        progress_callback(progress=progress)

    return True
