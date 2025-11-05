from smks_core.src.smks_utils.python import check_type


def check_matrix_is_valid(input_matrix: list[float]):
    check_type(input_matrix, list, 'input_matrix')
    if not len(input_matrix) == 16:
        raise ValueError(f'Expected a 16 floats list matrix, got: '
                         f'{input_matrix}')


def filter_fake_list_value(value) -> tuple:
    """
    cmds.getAttr sometimes returns a list containing a single tuple.
    Make sure that the value returned is the tuple and not a list with a
    tuple in it.
    Args:
        value:

    Returns:

    """
    if isinstance(value, list) and len(value) == 1:
        if isinstance(value[0], tuple):
            return value[0]
    return value
