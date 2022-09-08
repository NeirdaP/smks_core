def get_float_iterable(input_string):
    """
    Return a float list from given input_string
    :param input_string:
    :return: list containing floats
    :rtype: list
    """
    iterables = {
        '()': tuple,
        '[]': list,
    }
    for couple in list(iterables.keys()):
        _type = iterables.get(couple)
        start, end = couple
        if input_string.startswith(start) and not input_string.endswith(end):
            raise RuntimeError(
                'input_string {} starts like a {} with a \'{}\' but doesn\'t '
                'end with a \'{}\'.'.format(input_string, _type, start, end))
        if input_string.startswith(start) and input_string.endswith(end):
            content = input_string[1:-1].split(',')

            float_iterable = []
            for value in content:
                float_iterable.append(float(value))

            return float_iterable if _type is list else tuple(float_iterable)
    raise RuntimeError(
        'Unable to get a float iterable from input_string {} and _type {}'
        .format(input_string, _type))

