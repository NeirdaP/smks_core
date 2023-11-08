

class _AbstractLimb(object):
    """
    Class that wraps a LimbModel. Eventually creates and initializes it if only
    a LimbSettings instance is passed to the constructor.
    """
    def __init__(self):
        super().__init__()
