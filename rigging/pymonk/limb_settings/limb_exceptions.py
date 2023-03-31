class AssetNameError(Exception):
    def __init__(self, message):
        super(AssetNameError, self).__init__(message)


class MissingPymelLimbError(Exception):
    def __init__(self, message):
        super(MissingPymelLimbError, self).__init__(message)


class ColorError(Exception):
    def __init__(self, message):
        super(ColorError, self).__init__(message)
