from typing import List

from smks_core.src.smks_utils.python.object_types import check_type


def check_matrix_is_valid(input_matrix: List[float]):
    check_type(input_matrix, list, 'input_matrix')
    if not len(input_matrix) == 16:
        raise ValueError(f'Expected a 16 floats list matrix, got: '
                         f'{input_matrix}')
