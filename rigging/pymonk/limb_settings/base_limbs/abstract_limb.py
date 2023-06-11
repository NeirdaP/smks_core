from abc import abstractmethod

from smks_core.logging import LOGGER, SPACE
from smks_core.naming_conventions import DEFAULT_NAMING_CONVENTION_NAME
from smks_core.rigging.pymonk.limb_settings.limb_exceptions import ColorError

from smks_core.rigging.pymonk.pymonk_enum import PymonkEnum


class AbstractLimb(object):
    """
    Provide default settings base on each limb type
    """
    @abstractmethod
    def initialize(self, pymel_limb, global_index):
        pass

    @abstractmethod
    def get_guide_builder(self, pymel_limb):
        pass

    @abstractmethod
    def get_mod_builders(self, pymel_limb):
        pass

    @abstractmethod
    def get_rig_builders(self, pymel_limb):
        pass

    def __init__(self):
        super(AbstractLimb, self).__init__()
        # Stores the data (useful nodes, limb settings)
        self.side = PymonkEnum.CENTER
        # self.color = PymonkEnum.YELLOW
        self.increment = 0
        self.limb_sides = 1
        self.graph_offset = [0, 0]
        self.graph_position = [0, 0]

        self.direction = (0, 1, 0)
        self.up_direction = (0, 0, -1)

        self.aim_vector = (0, 1, 0)
        self.up_vector = (0, 0, -1)

        self.segments = 1
        self.auto_follow = True
        self.auto_mirror = True
        self.radius = 1.0
        self.add_fk = True
        self.add_ik = False
        self.orient_switch = False
        self.ribbon = False
        self.ribbon_sections = 5
        self.add_mid_anims = False
        self.naming_convention_name = DEFAULT_NAMING_CONVENTION_NAME

        self.length = 10
        self.mirror_vector = [-1, 1, 1]

    @property
    def limb_type(self):
        return self.__class__.__name__.lower()

    def set_side(self, side):
        side = side.lower()
        LOGGER.info(f'Initial self.side is {self.side}')
        LOGGER.info(f'{SPACE}side: {side} ({type(side)})')
        LOGGER.info(f'{SPACE}side: {self.side} ({type(self.side)})')
        LOGGER.info(f'{SPACE}PymonkEnum.SIDES: {PymonkEnum.SIDES}')
        LOGGER.info(f'{SPACE}self.side in PymonkEnum.SIDES: '
                    f'{self.side in PymonkEnum.SIDES}')
        tests = [side in PymonkEnum.SIDES, side in PymonkEnum.SIDES,
                 side != self.side]
        secondary_tests = [side in PymonkEnum.SIDES, self.side not in
                         PymonkEnum.SIDES, side != self.side]
        LOGGER.info(f'{SPACE}tests: {tests}')
        if all(tests) or all(secondary_tests):
            LOGGER.info(f'Mirroring from self.side ({self.side}) to side '
                        f'({side})...')
            self.mirror_side()
        else:
            LOGGER.info(f'No need to mirror (self.side: {self.side}, side: '
                        f'{side}.')
        self.side = side
        LOGGER.info(f'self.side is now: {self.side}')

    @property
    def color(self):
        color = PymonkEnum.SIDE_TO_COLOR.get(self.side)
        if not color:
            raise ColorError(f'Unable to get color from side {self.side}.')
        return color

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
