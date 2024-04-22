import os


def get_three_digits_number(input_number):
    return '{:0>3}'.format(input_number)


DEFAULT_VERSION = get_three_digits_number(1)


def get_sorted_file_names(file_names: list) -> list:
    """
    Strip given file paths from directory_path and extension and return them
    all sorted.
    """

    file_names = [os.path.splitext(_)[0] for _ in file_names]
    return sorted(file_names)


def get_latest_version(versions: list) -> str:
    """
    TODO - Check file date and sort by date?
    Args:
        versions:

    Returns: last index of given list (alphabetical order)
    """
    return versions[-1] if versions else None


def get_incremented_version(version):
    if isinstance(version, str) and not version.isdigit():
        raise ValueError(f'Expected digits version, got: {version} '
                         f'({type(version)}).')
    return get_three_digits_number(int(version) + 1)
