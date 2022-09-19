
DEFAULT_SIDE_COLOR = 'blue'


class AbstractLimb(object):
    def __init__(self):
        super(AbstractLimb, self).__init__()
        self.color = 'yellow'

    @property
    def name(self):
        return self.__class__.__name__


class CenterLimb(AbstractLimb):
    def __init__(self):
        super(CenterLimb, self).__init__()
        self.side = 'Center'
        self.color = 'yellow'


class SideLimb(AbstractLimb):
    def __init__(self):
        super(SideLimb, self).__init__()
        self.side = 'Left'
        self.color = DEFAULT_SIDE_COLOR
