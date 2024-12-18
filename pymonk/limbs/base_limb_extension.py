

class  BaseLimbExtension(object):
    def __init__(self, limb):
        super().__init__()
        self._limb = limb

    def __repr__(self):
        return f'{self.__class__.__name__}({self.limb.sided_unique_label})'

    @property
    def limb(self):
        return self._limb

    def connect_attr(self, source, destination, force=False, lock_source=False,
                     lock_destination=False):
        self.limb.elements.connect.connect_attr(source, destination,
                                                force=force,
                                                lock_source=lock_source,
                                                lock_destination=lock_destination)
