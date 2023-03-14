from smks_core.naming_conventions import DEFAULT_NAMING_CONVENTION_NAME
from smks_core.rigging.pymonk.maya_limb.builders.limb_initializer import \
    LimbInitializer

from smks_core.rigging.pymonk.pymonk_enum import PymonkEnum
from smks_core.rigging.pymonk.maya_limb.builders.guide_builder import \
    GuideBuilder
from smks_core.rigging.pymonk.maya_limb.builders.rig_builder \
    import RigBuilder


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

        self.direction = (0, 1, 0)
        self.up_direction = (0, 0, -1)

        self.aim_vector = (0, 1, 0)
        self.up_vector = (0, 0, -1)

        self.segments = 1
        self.ik_fk = 0
        self.orient_switch = 0
        self.naming_convention_name = DEFAULT_NAMING_CONVENTION_NAME

        self.length = 10

    def initialize(self, pymel_limb, global_index):
        LimbInitializer(pymel_limb, self, global_index)

    def get_guide_builder(self, pymel_limb):
        return GuideBuilder(pymel_limb, self)

    def get_mod_builders(self, pymel_limb):
        """
        Return a tuple of necessary ModBuilders (ModBuilders should be run
        prior to Rig Builders)
        :param pymel_limb:
        :type pymel_limb: PymelLimb
        :return: empty tuple
        :rtype: tuple()
        """
        return tuple()

    def get_rig_builders(self, pymel_limb):
        """
        Return a tuple of necessary RigBuilders
        :param pymel_limb:
        :type pymel_limb:
        :return: tuple of rig builder(s)
        :rtype: tuple
        """
        return RigBuilder(pymel_limb, self),

    @property
    def limb_type(self):
        return self.__class__.__name__.lower()

    def mirror_side(self, mirror_vector=(-1, 1, 1)):
        """
        mirror the LimbSettings according to given mirror_vector
        :param mirror_vector: 3d vector with one negative axis, default is
        negative x
        :type mirror_vector: tuple, list
        :return:
        :rtype:
        """
        # Mirror both direction and up direction
        self.direction = [a * b for a, b in zip(
            self.direction, mirror_vector)]
        self.up_direction = [a * b for a, b in zip(
            self.up_direction, mirror_vector)]
        self.aim_vector = [
            -1 * _ for _ in self.aim_vector]
        self.up_vector = [
            -1 * _ for _ in self.up_vector]
        self.color = PymonkEnum.RED
        self.graph_offset = [a * b for a, b in zip(
            self.graph_offset, mirror_vector)]
        self.graph_position = [a * b for a, b in zip(
            self.graph_position, mirror_vector)]


class CenterLimb(BaseLimb):
    def __init__(self):
        super(CenterLimb, self).__init__()
        self.side = PymonkEnum.CENTER
        self.color = PymonkEnum.YELLOW

        self.offset = self.direction


class SideLimb(BaseLimb):
    def __init__(self):
        super(SideLimb, self).__init__()
        self.side = PymonkEnum.LEFT
        self.color = PymonkEnum.BLUE

        self.direction = (1, 0, 0)
        self.up_direction = (0, 0, -1)
        self.offset = self.direction
