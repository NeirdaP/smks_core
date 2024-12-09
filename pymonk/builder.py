

class Builder(object):
    def __init__(self):
        super().__init__()
        self.allowed_elements = set()

    @property
    def limb(self):
        raise NotImplementedError()

    @property
    def root(self):
        raise NotImplementedError()
