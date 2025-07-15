from typing import Optional, List, Dict, Any

import pymel.core as pm
from maya import cmds

from smks_core.src.logging.singletons import LOGGER
from smks_core.src.maya.colors.utils import get_rgb_code_from_name
from smks_core.src.linguistics.naming_conventions.sides import SideName
from smks_core.src.maya.nodes.attributes.custom_attribute import CustomAttribute
from smks_core.src.maya.rigging.display import MAYA_RGB_COLORS, AnimTypes
from smks_core.src.maya.rigging.enums import RigMode
from smks_core.src.pymonk.core.enums.pymonk_enum import PymonkEnum
from smks_core.src.pymonk.core.exceptions.limb_models import (
    MissingLimbModelAttributeError)
from smks_core.src.pymonk.core.exceptions.limbs.limb import ColorError
from smks_core.src.pymonk.core.maya.limbs.attributes.limb_attributes import LimbAttribute
from smks_core.src.pymonk.core.maya.maya_limbs.maya_limb_attributes import \
    MayaLimbAttributes
from smks_core.src.pymonk.core.graph_settings.enums import (GraphicsSceneSetting)
from smks_core.src.pymonk.core.graph_settings.utils import get_units_from_pixels
from smks_core.src.python.maths.constants import AXES

from smks_core.src.python.maths.vectors.data_formats import Vector2, Vector3
from smks_core.src.python.maths.vectors.utils import get_axis_from_vector
from smks_core.src.python.object_types import check_type


class MayaLimbAttributeValues(MayaLimbAttributes):
    @property
    def global_index(self) -> int:
        return self.attribute.get_value(LimbAttribute.GLOBAL_INDEX)

    @global_index.setter
    def global_index(self, index: int):
        check_type(index, int, 'index')
        self.attribute.set(LimbAttribute.GLOBAL_INDEX, index)

    @property
    def side_enums(self) -> dict:
        return self.side_attr.getEnums()

    @property
    def side_index(self) -> int:
        return self.side_attr.get()

    @property
    def side(self) -> Optional[str]:
        """
        Returns:
            Enum label associated with current side enum index (Left, Right,
            Center, None).
        """
        side_name = self.side_enums.get(self.side_index)
        return side_name.lower() if side_name != 'None' else None

    @property
    def limb_sides(self) -> int:
        return self.attribute.get_value(LimbAttribute.LIMB_SIDES)

    @limb_sides.setter
    def limb_sides(self, limb_sides):
        if limb_sides not in (1, 3):
            raise ValueError(f'Expected a limb_sides of either 1 or 3, got '
                             f'{limb_sides}')
        self.attribute.set(LimbAttribute.LIMB_SIDES, limb_sides)

    @property
    def draw_style(self):
        return self.attribute.get_value('drawStyle')

    @draw_style.setter
    def draw_style(self, draw_style):
        self.model.drawStyle.set(draw_style)

    @property
    def build_type(self) -> str:
        return self.attribute.get_value(LimbAttribute.BUILD_TYPE)

    @build_type.setter
    def build_type(self, new_build_type: str):
        if not isinstance(new_build_type, str):
            raise ValueError('Expected a new_build_type of type str, got: '
                             f'{new_build_type} of type: '
                             f'{type(new_build_type)}.')
        self.attribute.set(LimbAttribute.BUILD_TYPE, new_build_type)

    @property
    def type(self) -> str:
        """
        TODO - REMOVE Later and use ony build_type instead
        Returns:
            build_type name string.
        """
        return self.build_type

    @property
    def increment(self) -> int:
        increment = self.attribute.get_value(LimbAttribute.INCREMENT)
        check_type(increment, int)
        if not increment >= 0:
            raise ValueError('Increment should be superior or equal to 0, '
                             f'got: {increment}.')
        return increment

    @increment.setter
    def increment(self, value):
        self.attribute.set(LimbAttribute.INCREMENT, value)

    @property
    def limb_label(self) -> str:
        """
        Note:
            limb_label is stored into the maya joint's otherType attribute.
        """
        return self.attribute.get_value(LimbAttribute.OTHER_TYPE)

    @limb_label.setter
    def limb_label(self, limb_label: str):
        """
        Note:
            limb_label is stored into the maya joint's otherType attribute.
        """
        self.attribute.set(LimbAttribute.TYPE, 18)
        self.attribute.set(LimbAttribute.OTHER_TYPE, limb_label)

    @property
    def color(self):
        color_name = self.attribute.get_value(LimbAttribute.COLOR)
        return get_rgb_code_from_name(color_name)

    @color.setter
    def color(self, color: str):
        if not color:
            raise ColorError(f'Expected a color, got {color} {type(color)}.')
        check_type(color, str, 'color')
        self.attribute.set(LimbAttribute.COLOR, color)

    @property
    def graph_position(self) -> Vector2:
        return Vector2(*self.attribute.get_value_or_default(
                LimbAttribute.GRAPH_POSITION))

    @graph_position.setter
    def graph_position(self, value: Vector2):
        self.attribute.set(LimbAttribute.GRAPH_POSITION, value)

    @property
    def graph_offset(self) -> Vector2:
        return Vector2(*self.attribute.get_value_or_default(
                LimbAttribute.GRAPH_OFFSET))

    @graph_offset.setter
    def graph_offset(self, value: Vector2):
        self.attribute.set(LimbAttribute.GRAPH_OFFSET, value)

    @property
    def graph_direction(self) -> Vector2:
        return Vector2(*self.attribute.get_value_or_default(
                LimbAttribute.GRAPH_DIRECTION))

    @graph_direction.setter
    def graph_direction(self, value: Vector2):
        self.attribute.set(LimbAttribute.GRAPH_DIRECTION, value)

    @property
    def secondary_graph_direction(self) -> Vector2:
        return Vector2(*self.attribute.get_value_or_default(
                LimbAttribute.SECONDARY_GRAPH_DIRECTION))

    @secondary_graph_direction.setter
    def secondary_graph_direction(self, value: Vector2):
        self.attribute.set(LimbAttribute.SECONDARY_GRAPH_DIRECTION, value)

    @property
    def units(self):
        return self.graph_representation.get_units()

    @property
    def guide_units(self):
        return self.graph_representation.get_guide_units()

    @property
    def aim_vector(self) -> Vector3:
        """
        Returns:
            [1, 0, 0], [0, 1, 0], [0, 0, 1], [-1, 0, 0], [0, -1, 0], [0, 0, -1]
        """
        return Vector3(*self.attribute.get_value(LimbAttribute.AIM_VECTOR))

    @aim_vector.setter
    def aim_vector(self, aim_vector: Vector3):
        self.attribute.set(LimbAttribute.AIM_VECTOR, aim_vector)

    @property
    def aim_axis_name(self) -> str:
        """
        Returns: 'x', 'y', 'z', '-x', '-y', '-z'
        """
        return get_axis_from_vector(self.aim_vector)

    @property
    def abs_aim_vector(self) -> Vector3:
        """
        Returns:
            [1, 0, 0], [0, 1, 0] or [0, 0, 1]
        """
        return self.aim_vector.absolute()

    @property
    def abs_aim_axis_name(self) -> str:
        """
        Returns:
            'x', 'y', 'z'
        """
        return get_axis_from_vector(self.abs_aim_vector)

    @property
    def up_vector(self) -> Vector3:
        """
        Returns:
            [1, 0, 0], [0, 1, 0], [0, 0, 1], [-1, 0, 0], [0, -1, 0], [0, 0, -1]
        """
        return self.attribute.get_value(LimbAttribute.UP_VECTOR)

    @up_vector.setter
    def up_vector(self, up_vector: Vector3):
        self.attribute.set(LimbAttribute.UP_VECTOR, up_vector)

    @property
    def third_vector(self):
        return self.aim_vector.cross_product(self.up_vector)

    @property
    def abs_third_vector(self):
        return self.third_vector.absolute()

    @property
    def abs_up_vector(self) -> Vector3:
        """
        Returns:
            [1, 0, 0], [0, 1, 0] or [0, 0, 1]
        """
        # return [abs(_) for _ in self.up_vector]
        return self.up_vector.absolute()

    @property
    def up_axis_name(self):
        return get_axis_from_vector(self.up_vector)

    @property
    def abs_up_axis_name(self) -> str:
        """
        Returns:
            'x', 'y', 'z'
        """
        return get_axis_from_vector(self.abs_up_vector)

    @property
    def abs_third_axis_name(self):
        """Return the third (neither aim nor up) axis' name."""
        major_axes = (self.abs_aim_axis_name, self.abs_up_axis_name)
        for axis in AXES:
            if axis not in major_axes:
                return axis

    @property
    def segments(self) -> int:
        return self.attribute.get_value_or_default(LimbAttribute.SEGMENTS)

    @segments.setter
    def segments(self, value: int):
        """
        Args:
            value: new segments value
        """
        self.attribute.set(LimbAttribute.SEGMENTS, value)

    @property
    def side_names(self) -> List[str]:
        limb_sides = self.limb_sides
        if limb_sides == 1:
            side_names = [self.side, ]
        elif limb_sides == 3:
            side_names = [SideName.EXPLICIT_CENTER, SideName.LEFT,
                          SideName.RIGHT]
        else:
            raise ValueError(f'Expected either a limb_sides value of 1 or 3, '
                             f'got {limb_sides}.')
        LOGGER.debug(f'Returning side_names: {side_names}')
        return side_names

    @property
    def radius(self) -> float:
        return self.attribute.get_value(LimbAttribute.RADIUS)

    @radius.setter
    def radius(self, radius: float):
        self.attribute.set(LimbAttribute.RADIUS, radius)

    @property
    def config(self) -> Dict[CustomAttribute, Any]:
        config_dict = {}
        for attr_name in LimbAttribute.LIMB_SETTINGS:
            try:
                value = self.attribute.get_value(attr_name)
                if attr_name in (LimbAttribute.GRAPH_POSITION,
                                 LimbAttribute.GRAPH_OFFSET):
                    config_dict[attr_name] = get_units_from_pixels(
                            value, factor=GraphicsSceneSetting.GRID_UNIT)
                elif attr_name == LimbAttribute.SIDE:
                    config_dict[attr_name] = self.side
                else:
                    config_dict[attr_name] = value
            except pm.MayaAttributeError:
                continue
        config_dict[LimbAttribute.RADIUS] = self.radius
        return config_dict

    @property
    def is_foot(self):
        if self.build_type == PymonkEnum.FOOT:
            return True
        return False

    @property
    def direction(self) -> Vector3:
        value = self.attribute.get_value_or_default(LimbAttribute.DIRECTION)
        return Vector3(*value)

    @direction.setter
    def direction(self, value: Vector3):
        self.attribute.set(LimbAttribute.DIRECTION, value)

    @property
    def up_direction(self) -> Vector3:
        return Vector3(*self.attribute.get_value_or_default(
                LimbAttribute.UP_DIRECTION))

    @up_direction.setter
    def up_direction(self, value: Vector3):
        self.attribute.set(LimbAttribute.UP_DIRECTION, value)

    @property
    def length(self) -> float:
        return self.attribute.get_value_or_default(LimbAttribute.LENGTH)

    @length.setter
    def length(self, value: float):
        self.attribute.set(LimbAttribute.LENGTH, value)

    @property
    def naming_convention_name(self) -> str:
        return self.attribute.get_value(
                LimbAttribute.NAMING_CONVENTION_NAME)

    @naming_convention_name.setter
    def naming_convention_name(self, name: str):
        self.attribute.set(LimbAttribute.NAMING_CONVENTION_NAME, name)

    @property
    def fk(self):
        return self.attribute.get_value(LimbAttribute.FK)

    @fk.setter
    def fk(self, value: float):
        if not 0 <= value <= 1:
            raise ValueError(f'Expected a float value between 0 and 1, got: '
                             f'{value}')
        self.attribute.set(LimbAttribute.IK, 1 - value)

    @property
    def ik(self):
        return self.attribute.get_value(LimbAttribute.IK)

    @ik.setter
    def ik(self, value: float):
        if not 0 <= value <= 1:
            raise ValueError(f'Expected a float value between 0 and 1, got: '
                             f'{value}')
        try:
            self.attribute.set(LimbAttribute.IK, value)
        except RuntimeError as e:

            input_connections = pm.listConnections(self.ik_attr, p=True,
                                                   s=True, d=False)
            assert len(input_connections) == 1, ('Expected only one '
                                                 f'connection, got '
                                                 f'{input_connections}.')
            leader_attr = pm.PyNode(input_connections[0])
            LOGGER.warning(f'{e}. Setting leader_attr: {leader_attr} instead.')
            leader_attr.set(value)

    @property
    def ik_color(self):
        return MAYA_RGB_COLORS[AnimTypes.IK][self.side]

    @property
    def switch_color(self):
        return MAYA_RGB_COLORS[AnimTypes.SWITCH][self.side]

    @property
    def base_position(self):
        return cmds.xform(f'{self.model}', q=True, ws=True, t=True)

    @property
    def sections(self):
        return self.attribute.get_value(LimbAttribute.SECTIONS)

    @property
    def add_mid_anims(self):
        return self.attribute.get_value(LimbAttribute.ADD_MID_ANIMS)

    @property
    def rig_mode(self) -> int:
        try:
            return self.attribute.get_value(LimbAttribute.RIG_MODE)
        except MissingLimbModelAttributeError as e:
            LOGGER.info(f'{e}')
            return RigMode.DEFAULT
