# Local
from .versioning import get_incremented_file_path
from .json_utils import write_json_file, get_ordered_dict_from_file


class FileManager:

    @staticmethod
    def write_file(data, file_path):
        if write_json_file(data, file_path):
            return file_path
        return None

    @staticmethod
    def get_incremented_file_path(directory, ext):
        return get_incremented_file_path(directory, ext)

    @staticmethod
    def get_ordered_dict_from_file(file_path):
        return get_ordered_dict_from_file(file_path)
