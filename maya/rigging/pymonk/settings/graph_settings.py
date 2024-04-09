

class GraphSettings:
    GRID_UNIT = 50
    CORNER_RADIUS = 10
    MARGIN = 10


def get_pixels_from_units(value):
    """
    Multiply x, and y unit amounts by Grid Unit to get the appropriate
    amount of pixels for both x and y.
    :param value: tuple or list of 2 int values
    :type value: (int, int), [int, int]
    :return: list of two integers, for x and y pixel amounts.
    :rtype: [int, int]
    """
    if len(value) != 2:
        raise IndexError(f'Expected a 2 components value, got: {value}.')
    pixels = [v * GraphSettings.GRID_UNIT for v in value]
    if len(pixels) != 2:
        raise IndexError(f'Expected a 2 components pixels value, got: '
                         f'{pixels}.')
    return pixels


def get_units_from_pixels(value):
    """
    Divide x, and y pixel amounts by Grid Unit to get the appropriate
    amount of units for both x and y.
    :param value: tuple or list of 2 int values
    :type value: (int, int), [int, int]
    :return: list of two integers, for x and y pixel amounts.
    :rtype: [int, int]
    """
    if len(value) != 2:
        raise IndexError(f'Expected a 2 components value, got: {value}.')
    pixels = [float(v) / GraphSettings.GRID_UNIT for v in value]
    if len(pixels) != 2:
        raise IndexError(f'Expected a 2 components pixels value, got: '
                         f'{pixels}.')
    return pixels
