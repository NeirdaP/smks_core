

class FileTypeError(Exception):
    def __init__(self, message):
        super(FileTypeError, self).__init__(message)


class ListSizeError(Exception):
    def __init__(self, message):
        super(ListSizeError, self).__init__(message)
