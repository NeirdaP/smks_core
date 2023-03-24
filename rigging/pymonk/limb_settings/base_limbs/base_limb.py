from smks_core.logging import LOGGER, SPACE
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
        # self.color = PymonkEnum.YELLOW
        self.increment = 0
        self.graph_offset = [0, 0]
        self.graph_position = [0, 0]

        self.direction = (0, 1, 0)
        self.up_direction = (0, 0, -1)

        self.aim_vector = (0, 1, 0)
        self.up_vector = (0, 0, -1)

        self.segments = 1
        self.ik_fk = False
        self.orient_switch = False
        self.ribbon = False
        self.naming_convention_name = DEFAULT_NAMING_CONVENTION_NAME

        self.length = 10
        self.mirror_vector = [-1, 1, 1]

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

    def set_side(self, side):
        side = side.lower()
        LOGGER.info(f'Initial self.side is {self.side}')
        LOGGER.info(f'{SPACE}side: {side}')
        tests = [side in PymonkEnum.SIDES, self.side in PymonkEnum.SIDES,
                 side != self.side]
        LOGGER.info(f'{SPACE}tests: {tests}')
        if all(tests):
            self.mirror_side()
        self.side = side
        LOGGER.info(f'self.side is now: {self.side}')

    @property
    def color(self):
        if self.side == PymonkEnum.LEFT:
            return PymonkEnum.BLUE
        elif self.side == PymonkEnum.RIGHT:
            return PymonkEnum.RED
        else:
            return PymonkEnum.YELLOW

    def apply_mirror_vector(self, input_vector):
        return [a * b for a, b in zip(input_vector, self.mirror_vector)]

    def mirror_side(self, mirror_vector=(-1, 1, 1)):
        """
        mirror the LimbSettings according to given mirror_vector
        :param mirror_vector: 3d vector with one negative axis, default is
        negative x
        :type mirror_vector: tuple, list
        :return:
        :rtype:
        """
        LOGGER.info(f'self.direction: {self.direction}')
        LOGGER.info(f'self.up_direction: {self.up_direction}')
        LOGGER.info(f'self.aim_vector: {self.aim_vector}')
        LOGGER.info(f'self.up_vector: {self.up_vector}')
        LOGGER.info(f'self.graph_offset: {self.graph_offset}')
        LOGGER.info(f'self.graph_position: {self.graph_position}')

        self.mirror_vector = mirror_vector
        LOGGER.info(f'self.mirror_vector: {self.mirror_vector}')

        LOGGER.info(f'Mirroring {self} side...')
        # Mirror both direction and up direction
        self.direction = self.apply_mirror_vector(self.direction)
        self.up_direction = self.apply_mirror_vector(self.up_direction)
        self.aim_vector = [-1 * _ for _ in self.aim_vector]
        self.up_vector = [-1 * _ for _ in self.up_vector]
        self.graph_offset = self.apply_mirror_vector(self.graph_offset)
        self.graph_position = self.apply_mirror_vector(self.graph_position)

        LOGGER.info(f'self.direction: {self.direction}')
        LOGGER.info(f'self.up_direction: {self.up_direction}')
        LOGGER.info(f'self.aim_vector: {self.aim_vector}')
        LOGGER.info(f'self.up_vector: {self.up_vector}')
        LOGGER.info(f'self.graph_offset: {self.graph_offset}')
        LOGGER.info(f'self.graph_position: {self.graph_position}')
