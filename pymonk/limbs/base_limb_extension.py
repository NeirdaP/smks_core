

class BaseLimbExtension(object):
    def __init__(self, limb):
        super().__init__()
        self._limb = limb

    def __repr__(self):
        return f'{self.__class__.__name__}({self.limb.sided_unique_label})'

    @property
    def limb(self):
        return self._limb
