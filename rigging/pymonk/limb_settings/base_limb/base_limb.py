from smks_core.naming_conventions import DEFAULT_NAMING_CONVENTION_NAME

from smks_core.rigging.pymonk.pymonk_enum import PymonkEnum


class BaseLimb(object):
    """
    Provide default settings base on each limb type
    """

    def __init__(self):
        super(BaseLimb, self).__init__()
        # Stores the data (useful nodes, limb settings)
        self.side = PymonkEnum.CENTER
        self.color = PymonkEnum.YELLOW
        self.graph_offset = [0, 0]
        self.graph_position = [0, 0]

        self.aim_vector = (0, 1, 0)
        self.up_vector = (0, 0, -1)

        self.segments = 1
        self.ik_fk = 0
        self.orient_switch = 0
        self.naming_convention_name = DEFAULT_NAMING_CONVENTION_NAME

        self.length = 10

    @property
    def limb_type(self):
        return self.__class__.__name__.lower()
