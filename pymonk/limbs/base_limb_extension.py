

class BaseLimbExtension(object):
    def __init__(self, limb):
        super().__init__()
        self._limb = limb

    @property
    def limb(self):
        return self._limb
