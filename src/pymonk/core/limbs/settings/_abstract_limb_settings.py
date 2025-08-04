from smks_core.src.logging.singletons import LOGGER
from smks_core.src.maya.maths.constants import MIRROR_VECTOR
from smks_core.src.maya.naming_conventions.constants import (
    DEFAULT_NAMING_CONVENTION_NAME)
from smks_core.src.linguistics.naming_conventions.sides import (SideName,
                                                                MIRROR_SIDES)


from smks_core.src.pymonk.core.enums.pymonk_enum import PymonkEnum
from smks_core.src.pymonk.core.exceptions.limbs.limb import (LimbTypeError,
                                                             ColorError)
from smks_core.src.python.maths.vectors.data_formats import Vector3
from smks_core.src.python.object_types import check_type


class _AbstractLimbSettings:
    """
    Provide default settings based on each limbs type
    """
    def __init__(self):
        # Stores the data (useful nodes, limbs settings)
        self._asset_name = None
        self._global_index = None
        self._naming_convention_name = DEFAULT_NAMING_CONVENTION_NAME

        self.side = SideName.CENTER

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
        self.is_fk_chain = False
        self.add_ik = False
        self.fk_orient_switch = False
        self.fk_parent_switch = False
        self.ik_parent_switch = False
        self.add_ribbon = False
        self.add_mid_anims = False
        self.add_ik_spline = False

        self.sections = 5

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

        self.stretch_amount = 1
        self.mass_comp_amount = 0
        self.rig_mode = 0

        self.geometries_visibility_switch = False

        self.left_handed = False  # right-handed by default, like Maya

    # region Properties
    @property
    def global_index(self):
        return self._global_index

    @global_index.setter
    def global_index(self, value):
        check_type(value, int, 'value')
        self._global_index = value

    @property
    def naming_convention_name(self) -> str:
        return self._naming_convention_name

    @naming_convention_name.setter
    def naming_convention_name(self, name: str):
        check_type(name, str, 'naming_convention_name')
        self._naming_convention_name = name

    @property
    def color(self) -> str:
        color_name: str = PymonkEnum.SIDE_TO_COLOR.get(self.side).value
        LOGGER.info(f'color_name: {color_name}')
        if not color_name:
            raise ColorError(f'Unable to get color from side {self.side}.')
        return color_name

    @property
    def asset_name(self):
        return None

    @asset_name.setter
    def asset_name(self, asset_name):
        raise LimbTypeError(
            'Asset name can only be set for Limbs of type Root')
    # endregion

    # region Class Methods
    @classmethod
    def get_build_type(cls) -> str:
        """
        Returns:
            Build style used by Pymonk system to identify the builders to run.
        """
        return cls.__name__.lower()

    @classmethod
    def get_limb_label(cls) -> str:
        """
        Returns:
            Maya Joint label used for naming and skin weights mirroring.
        """
        return cls.get_build_type()
    # endregion

    # region Public Methods
    def set_side(self, new_side: SideName):
        side = new_side.lower()

        # Mirror the side if needed
        if self._should_mirror:
            self.mirror_side()
            self.side = side
        LOGGER.warning(f'No need to mirror (self.side: {self.side} is already '
                       f'the same as side: {side}.')

    def apply_mirror_vector(self, input_vector):
        return [a * b for a, b in zip(input_vector, self.mirror_vector)]

    def mirror_side(self, mirror_vector: Vector3=MIRROR_VECTOR):
        """
        Mirror both direction and up direction of the LimbSettings, according
        to the given mirror_vector.
        Args:
            mirror_vector: 3d vector with one negative axis, default is
            negative x
        """
        self.mirror_vector = mirror_vector

        if self.left_handed:
            LOGGER.warning(f'self: {self} is left handed '
                           f'and will not be symmetrized.')
        else:
            LOGGER.info(f'symmetrizing self: {self}...')
            self.direction = self.apply_mirror_vector(self.direction)
            self.up_direction = self.apply_mirror_vector(self.up_direction)
            self.aim_vector = [-1 * _ for _ in self.aim_vector]
            self.up_vector = [-1 * _ for _ in self.up_vector]

        self.graph_offset = self.apply_mirror_vector(self.graph_offset)
        self.graph_position = self.apply_mirror_vector(self.graph_position)

    def set_config(self, config_dict):
        """
        Update object attributes with values from a dictionary.
        This method updates the attributes of the object with values from the
        provided `config_dict`. Each key in the dictionary corresponds to an
        attribute name, and the associated value is assigned to that
        attribute using the `__dict__.update()` method.
        Args:
            config_dict (dict): A dictionary containing attribute-value pairs.
        """
        self.__dict__.update(config_dict)
    # endregion

    # region Private Methods
    def _should_mirror(self, side) -> bool:
        """
        Define the condition to decide if mirroring is required
        Args:
            side:

        Returns bool:
            True if mirroring is necessary based on current side attribute's
            value and given new side argument.
        """
        return side in MIRROR_SIDES and side != self.side
    # endregion
