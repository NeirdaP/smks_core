class AssetNameError(Exception):
    def __init__(self, message):
        super(AssetNameError, self).__init__(message)
