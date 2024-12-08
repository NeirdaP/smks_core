

class Builder(object):
    def __init__(self):
        super().__init__()
        self._limb = None

    @property
    def limb(self):
        raise NotImplementedError()

    @property
    def root(self):
        raise NotImplementedError()
