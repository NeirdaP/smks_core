from smks_core.rigging.pymonk.settings.pymonk_enum import PymonkEnum


class _AbstractLimb(object):
    """
    Class that wraps a LimbModel. Eventually creates and initializes it if only
    a LimbSettings instance is passed to the constructor.
    """
    def __init__(self, limb_model=None, limb_settings=None):
        super(_AbstractLimb, self).__init__()
