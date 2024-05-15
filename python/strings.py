def get_float_iterable(input_string) -> list:
    """
    Return a float list from given input_string
    :param input_string:
    :return: list containing floats
    :rtype: list
    """
    iterables = {'()': tuple, '[]': list}
    _type = None
    for couple in list(iterables.keys()):
        _type = iterables.get(couple)
        start, end = couple
        start_is_valid = input_string.startswith(start)
        end_is_valid = input_string.endswith(end)

        if start_is_valid :
            if not end_is_valid:
                raise RuntimeError(f'input_string {input_string} starts like '
                                   f'a {_type} with a \'{start}\' but does '
                                   f'not end with a: \'{end}\'.')
            content = input_string[1:-1].split(',')

            float_iterable = []
            for value in content:
                float_iterable.append(float(value))

            return float_iterable if _type is list else tuple(float_iterable)

    raise RuntimeError(f'Unable to get a float iterable from input_string '
                       f'{input_string} and _type {_type}')
