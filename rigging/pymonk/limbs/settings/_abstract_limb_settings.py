from abc import abstractmethod

from smks_core.logging import LOGGER
from smks_core.naming_conventions import DEFAULT_NAMING_CONVENTION_NAME
from smks_core.rigging.pymonk.limbs.settings.limb_exceptions import (
    ColorError, LimbTypeError)

from smks_core.rigging.pymonk.settings.pymonk_enum import PymonkEnum


class _AbstractLimbSettings(object):
    """
    Provide default settings based on each limbs type
    """

    @abstractmethod
    def initialize(self, pymel_limb):
        pass

    @abstractmethod
    def get_guide_builders(self, pymel_limb) -> list:
        pass

    @abstractmethod
    def get_mod_builders(self, pymel_limb) -> list:
        pass

    @abstractmethod
    def get_rig_builders(self, pymel_limb) -> list:
        pass

    def __init__(self):
        super().__init__()
        # Stores the data (useful nodes, limbs settings)
        self._asset_name = None
        self._global_index = None

        self.side = PymonkEnum.CENTER
        self.limb_sides = 1

        self.increment = 0

        self.radius = 1.0
        self.segments = 1

        # Behavior
        self.auto_follow = True
        self.auto_mirror = True

        self.mirror_vector = [-1, 1, 1]

        # Rig Build Settings
        self.add_fk = True
        self.add_ik = False
        self.fk_orient_switch = False
        self.fk_parent_switch = False
        self.ik_parent_switch = False
        self.add_ribbon = False
        self.add_mid_anims = False
        self.add_ik_spline = False

        self.sections = 5

        self.naming_convention_name = DEFAULT_NAMING_CONVENTION_NAME

        # Maya scene coordinates
        self.length = 10
        self.direction = (0, 1, 0)
        self.up_direction = (0, 0, -1)

        self.aim_vector = (0, 1, 0)
        self.up_vector = (0, 0, -1)

        # QGraphicsScene coordinates
        self.graph_offset = [0, 0]
        self.graph_position = [0, 0]
        self.graph_direction = [1, 0]
        self.secondary_graph_direction = [0, 1]

        self.stretch_amount = 0
        self.mass_comp_amount = 0

    @property
    def global_index(self):
        return self._global_index

    @global_index.setter
    def global_index(self, value):
        assert isinstance(value, int), ('Expected a value of type int, '
                                        f'got: {value} of type {type(value)}.')
        self._global_index = value

    @property
    def limb_type(self):
        return self.__class__.__name__.lower()

    def set_side(self, side):
        side = side.lower()
        tests = [side in PymonkEnum.MIRROR_SIDES, side in PymonkEnum.MIRROR_SIDES,
                 side != self.side]
        secondary_tests = [side in PymonkEnum.MIRROR_SIDES, self.side not in
                           PymonkEnum.MIRROR_SIDES, side != self.side]
        if all(tests) or all(secondary_tests):
            self.mirror_side()
        else:
            LOGGER.debug(f'No need to mirror (self.side: {self.side}, side: '
                         f'{side}.')
        self.side = side

    @property
    def color(self):
        color = PymonkEnum.SIDE_TO_COLOR.get(self.side)
        if not color:
            raise ColorError(f'Unable to get color from side {self.side}.')
        return color

    @property
    def asset_name(self):
        return None

    @asset_name.setter
    def asset_name(self, asset_name):
        raise LimbTypeError('Asset name can only be set for Limbs of type Root')


    def apply_mirror_vector(self, input_vector):
        return [a * b for a, b in zip(input_vector, self.mirror_vector)]

    def mirror_side(self, mirror_vector=(-1, 1, 1)):
        """
        Mirror both direction and up direction of the LimbSettings, according
        to the given mirror_vector.
        :param mirror_vector: 3d vector with one negative axis, default is
        negative x
        :type mirror_vector: (int, int, int), [int, int, int]
        """
        self.mirror_vector = mirror_vector

        self.direction = self.apply_mirror_vector(self.direction)
        self.up_direction = self.apply_mirror_vector(self.up_direction)
        self.aim_vector = [-1 * _ for _ in self.aim_vector]
        self.up_vector = [-1 * _ for _ in self.up_vector]
        self.graph_offset = self.apply_mirror_vector(self.graph_offset)
        self.graph_position = self.apply_mirror_vector(self.graph_position)

    def set_config(self, config_dict):
        """
        Update object attributes with values from a dictionary.
        This method updates the attributes of the object with values from the provided
        `config_dict`. Each key in the dictionary corresponds to an attribute name, and the
        associated value is assigned to that attribute using the `__dict__.update()` method.
        Args:
            config_dict (dict): A dictionary containing attribute-value pairs.
        """
        self.__dict__.update(config_dict)
