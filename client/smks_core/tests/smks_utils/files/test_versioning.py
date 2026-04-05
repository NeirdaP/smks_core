# ─────────────────────────────────────────────────────────────
# Standard library
from pathlib import Path


def test_increment_file_path():
    """
    'apple123banana45cherry6'
    ['apple', 123, 'banana', 45, 'cherry', 6]
    """
    from smks_core.src.smks_utils.files import increment_file_path
    directory_path = r'C:\Users\simon.reynaud\Documents\Rig\skin\pCube1'
    test_version = '000'
    expected_version = '001'
    # prefix = 'apple'
    prefix = ''
    # suffix = 'banana_cherry.ext'
    suffix = '.ext'
    test_file_name = Path(f'{prefix}{test_version}{suffix}')
    expected_file_name = Path(f'{prefix}{expected_version}{suffix}')

    test_file_path = Path(directory_path, test_file_name)
    expected_file_path = Path(directory_path, expected_file_name)

    incremented_file_path = increment_file_path(test_file_path)
    incremented_file_path = Path(incremented_file_path)

    print(test_file_path)
    print(incremented_file_path)
    print(expected_file_path)

    assert incremented_file_path == expected_file_path, (
        f'Expected: {expected_file_path}, got: {incremented_file_path}.')


def test_get_incremented_file_path():
    from smks_core.src.smks_utils.files import (
        get_incremented_file_path)
    directory_path = Path(r'C:\Users\simon.reynaud\Documents\Rig\skin\pCube1')
    file_suffix = 'rebuild_backup'
    ext = 'json'
    result = get_incremented_file_path(directory_path, ext,
                                     file_suffix=file_suffix)
    expected_file_path = Path(f'{directory_path}',
                              f'017_{file_suffix}.{ext}')
    assert result == expected_file_path, (
        f'Expected: {expected_file_path}, got: {result}.')
