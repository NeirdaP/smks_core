# Keep this function separated from the rest, to avoid circular imports
from smks_core.src.files.utils import (get_user_temp_directory,
                                       prepare_directory)


def get_smks_core_logs_directory(logger_name='smks_core'):
    """'C:\\Users\\SIMON~1.REY\\AppData\\Local\\Temp\\smks_core_logs'"""
    user_temp_directory = get_user_temp_directory()
    directory_path = user_temp_directory.joinpath(f'{logger_name}_logs')
    prepare_directory(directory_path)
    return directory_path.joinpath(f'{logger_name}_log.txt')
