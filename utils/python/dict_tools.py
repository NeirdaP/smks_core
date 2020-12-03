"""dict tools module"""
import logging
import ast


def string_as_dict(string_input):
    logging.debug('string_input: {}'.format(string_input))
    if string_input == '':
        raise ValueError('String input should not be empty')
    clean_string = string_input.replace('null', 'None')
    logging.debug('clean_string: {}'.format(clean_string))
    return ast.literal_eval(clean_string)
