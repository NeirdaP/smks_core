

class FileTypeError(Exception):
    def __init__(self, message):
        super(FileTypeError, self).__init__(message)
