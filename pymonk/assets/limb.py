

class Limb(object):
    """
    Class that wraps and controls a LimbModel. Eventually creates and
    initializes it if only a LimbSettings instance is passed to the
    constructor.
    """

    _LIMB_MODEL_TYPE = None

    def __init__(self):
        super().__init__()
        self._LIMB_TYPE = self.__class__
