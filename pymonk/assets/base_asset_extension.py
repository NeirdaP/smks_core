

class BaseAssetExtension(object):
    def __init__(self, asset):
        super().__init__()
        self._asset = None

    @property
    def asset(self):
        return self._asset
