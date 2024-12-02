from typing import Optional, Any, List, Tuple

import pymel.core as pm
from maya import cmds
from pymel.core.datatypes import Vector

from smks_core.logging import LOGGER
from smks_core.maya.naming_conventions.enums import SupaSides
from smks_core.maya.nodes.attributes.custom_attribute import CustomAttribute
from smks_core.pymonk.enums.pymonk_enum import PymonkEnum
from smks_core.pymonk.exceptions import MissingLimbModelAttributeError
from smks_core.pymonk.limbs.settings.limb_exceptions import ColorError
from smks_core.pymonk.maya.attribute_registry import AttributeRegistry
from smks_core.pymonk.maya.limb_model_decorators import unlock_limb_model
from smks_core.python.math_tools import get_axis_from_vector
from smks_core.python.object_types import check_type
from smks_core.pymonk.maya.maya_limb_attribute_manager import (
    MayaLimbAttributeManager)


class MayaLimbAttributeValueManager(MayaLimbAttributeManager):
    def __init__(self, limb):
        super().__init__(limb)

    @property
    def global_index(self) -> int:
        return self.get_value(AttributeRegistry.GLOBAL_INDEX)

    @global_index.setter
    def global_index(self, index: int):
        check_type(index, int, 'index')
        self.set(AttributeRegistry.GLOBAL_INDEX, index)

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
        return self.get_value(AttributeRegistry.LIMB_SIDES)

    @limb_sides.setter
    def limb_sides(self, limb_sides):
        if limb_sides not in (1, 3):
            raise ValueError(f'Expected a limb_sides of either 1 or 3, got '
                             f'{limb_sides}')
        self.set(AttributeRegistry.LIMB_SIDES, limb_sides)

    @property
    def draw_style(self):
        return self.get_value('drawStyle')

    @draw_style.setter
    def draw_style(self, draw_style):
        self.limb.model.drawStyle.set(draw_style)

    @property
    def build_type(self) -> str:
        LOGGER.info('Getting build_type...')
        LOGGER.info(f'build_type_attr: '
                    f'{self.get(AttributeRegistry.BUILD_TYPE)}')
        return self.get_value(AttributeRegistry.BUILD_TYPE)

    @build_type.setter
    def build_type(self, new_build_type: str):
        LOGGER.info(f'Setting {self}\'s new_build_type: {new_build_type} ...')
        if not isinstance(new_build_type, str):
            raise ValueError('Expected a new_build_type of type str, got: '
                             f'{new_build_type} of type: '
                             f'{type(new_build_type)}.')
        self.set(AttributeRegistry.BUILD_TYPE, new_build_type)

    @property
    def type(self) -> str:
        """
        TODO - REMOVE Later and use ony build_type instead
        Returns:
            build_type name string.
        """
        # if self.model is None:
        #     return None
        # build_type = f'{self.model}.{AttributeRegistry.BUILD_TYPE}'
        # value = cmds.getAttr(build_type)
        # check_type(value, str, 'core_name')
        # return value
        return self.build_type

    @property
    def increment(self) -> int:
        return self.get_value(AttributeRegistry.INCREMENT)

    @increment.setter
    def increment(self, value):
        self.set(AttributeRegistry.INCREMENT, value)

    @property
    def limb_label(self) -> str:
        return self.get_value(AttributeRegistry.LIMB_LABEL)

    @limb_label.setter
    def limb_label(self, limb_label: str):
        self.set(AttributeRegistry.LIMB_LABEL, limb_label)

    @property
    def color(self):
        return self.get_value(AttributeRegistry.COLOR)

    @color.setter
    def color(self, color: str):
        if not color:
            raise ColorError(f'Expected a color, got {color} {type(color)}.')
        check_type(color, str, 'color')
        self.set(AttributeRegistry.COLOR, color)

    @property
    def graph_direction_x(self) -> int:
        return self.graph_direction[0]

    @property
    def graph_direction_y(self) -> int:
        return self.graph_direction[1]

    @property
    def aim_vector(self) -> List[int]:
        """
        Returns:
            [1, 0, 0], [0, 1, 0], [0, 0, 1], [-1, 0, 0], [0, -1, 0], [0, 0, -1]
        """
        return self.get_value(AttributeRegistry.AIM_VECTOR)

    @property
    def aim_vector_name(self) -> str:
        """
        Returns: 'x', 'y', 'z', '-x', '-y', '-z'
        """
        return get_axis_from_vector(self.aim_vector)

    @property
    def abs_aim_vector(self) -> List[int]:
        """
        Returns:
            [1, 0, 0], [0, 1, 0] or [0, 0, 1]
        """
        return [abs(_) for _ in self.aim_vector]

    @property
    def abs_aim_vector_name(self) -> str:
        """
        Returns:
            'x', 'y', 'z'
        """
        return get_axis_from_vector(self.abs_aim_vector)

    @property
    def up_vector(self) -> List[int]:
        """
        Returns:
            [1, 0, 0], [0, 1, 0], [0, 0, 1], [-1, 0, 0], [0, -1, 0], [0, 0, -1]
        """
        return self.limb.get_attribute_value(AttributeRegistry.UP_VECTOR)

    @property
    def abs_up_vector(self) -> List[int]:
        """
        Returns:
            [1, 0, 0], [0, 1, 0] or [0, 0, 1]
        """
        return [abs(_) for _ in self.up_vector]

    @property
    def sided_unique_label(self) -> str:
        """
        Returns: <side>_<unique_label>
        """
        return f'{self.limb.side}_{self.limb.unique_label}'

    @property
    def is_foot(self):
        if self.limb.type == PymonkEnum.FOOT:
            return True
        return False

    @property
    def segments(self) -> int:
        return self.get_value_or_default(AttributeRegistry.SEGMENTS)

    @segments.setter
    def segments(self, value: int):
        """
        Args:
            value: new segments value
        """
        self.set(AttributeRegistry.SEGMENTS, value)

    @property
    def side_names(self) -> tuple:
        limb_sides = self.limb_sides
        if limb_sides == 1:
            side_names = (self.limb.attribute.side, )
        elif limb_sides == 3:
            side_names = (SupaSides.EXPLICIT_CENTER, SupaSides.LEFT,
                          SupaSides.RIGHT)
        else:
            raise ValueError(f'Expected either a limb_sides value of 1 or 3, '
                             f'got {limb_sides}.')
        LOGGER.debug(f'Returning side_names: {side_names}')
        return side_names

    @property
    def radius(self) -> float:
        return self.get_value(AttributeRegistry.RADIUS)

    @radius.setter
    def radius(self, radius: float):
        self.set(AttributeRegistry.RADIUS, radius)

    @property
    def parent_radius(self) -> float:
        return self.limb.parent.radius

    @property
    def direction(self) -> Tuple[float, float, float]:
        value = self.get_value_or_default(AttributeRegistry.DIRECTION)

    @direction.setter
    def direction(self, value):
        self.set(AttributeRegistry.DIRECTION, value)

    @property
    def up_direction(self) -> tuple:
        return self.get_value_or_default(AttributeRegistry.UP_DIRECTION)

    @up_direction.setter
    def up_direction(self, value):
        self.set(AttributeRegistry.UP_DIRECTION, value)

    @property
    def length(self) -> float:
        return self.get_value_or_default(AttributeRegistry.LENGTH)

    @length.setter
    def length(self, value):
        self.set(AttributeRegistry.LENGTH, value)

    @property
    def graph_position(self) -> tuple:
        return self.get_value_or_default(AttributeRegistry.GRAPH_POSITION)

    @graph_position.setter
    def graph_position(self, value):
        self.set(AttributeRegistry.GRAPH_POSITION, value)

    @property
    def graph_offset(self) -> tuple:
        return self.get_value_or_default(AttributeRegistry.GRAPH_OFFSET)

    @graph_offset.setter
    def graph_offset(self, value):
        self.limb.set_attribute(AttributeRegistry.GRAPH_OFFSET, value)

    @property
    def graph_direction(self) -> tuple:
        return self.get_value_or_default(AttributeRegistry.GRAPH_DIRECTION)

    @graph_direction.setter
    def graph_direction(self, value):
        self.set(AttributeRegistry.GRAPH_DIRECTION, value)

    @property
    def secondary_graph_direction(self) -> tuple:
        return self.get_value_or_default(
                AttributeRegistry.SECONDARY_GRAPH_DIRECTION)

    @property
    def naming_convention_name(self) -> str:
        return self.get_value(AttributeRegistry.NAMING_CONVENTION_NAME)

    @naming_convention_name.setter
    def naming_convention_name(self, name: str):
        self.set(AttributeRegistry.NAMING_CONVENTION_NAME, name)

    @property
    def add_fk(self) -> bool:
        return self.get_value_or_default(AttributeRegistry.ADD_FK)

    @property
    def add_ik(self) -> bool:
        return self.get_value_or_default(AttributeRegistry.ADD_IK)

    @property
    def add_ribbon(self) -> bool:
        return self.get_value_or_default(AttributeRegistry.ADD_RIBBON)

    @property
    def add_ik_spline(self) -> bool:
        return self.get_value_or_default(AttributeRegistry.ADD_IK_SPLINE)

    @property
    def fk(self):
        return self.get_value(AttributeRegistry.FK)

    @fk.setter
    def fk(self, state):
        self.set(AttributeRegistry.IK, 1 - state)

    @property
    def ik(self):
        return self.get_value(AttributeRegistry.IK)

    @ik.setter
    def ik(self, state):
        try:
            self.set(AttributeRegistry.IK, state)
        except RuntimeError as e:

            input_connections = pm.listConnections(self.ik_attr, p=True,
                                                   s=True, d=False)
            assert len(input_connections) == 1, ('Expected only one '
                                                 f'connection, got '
                                                 f'{input_connections}.')
            leader_attr = pm.PyNode(input_connections[0])
            LOGGER.warning(f'{e}. Setting leader_attr: {leader_attr} instead.')
            leader_attr.set(state)

    @property
    def auto_mirror(self):
        return self.get_value(AttributeRegistry.AUTO_MIRROR)

    def set_side(self, side, lock=False):
        if side.lower() == 'explicit_center':
            side = PymonkEnum.CENTER
        self.limb.model.side.set(lock=False)
        self.limb.model.side.set(str(side).capitalize(), lock=lock)

    def set_type(self, limb_type: str, lock=False):
        self.limb.model.otherType.set(lock=False)
        self.limb.model.otherType.set(limb_type, lock=lock)

    def get_value(self, attribute_model):
        """

        Args:
            attribute_model:

        Returns:

        """
        try:
            node_attribute_name = f'{self.limb.model}.{attribute_model}'
            LOGGER.info(f'Getting value from attribute: {node_attribute_name}')
            value = cmds.getAttr(node_attribute_name)
            # filter 1 item lists
            if isinstance(value, list) and len(value) == 1:
                if isinstance(value[0], tuple):
                    output = value[0]
                    LOGGER.info(f'Returning output: {output}')
                    return value[0]
            LOGGER.info(f'Returning value: {value}')
            return value
        except ValueError as e:
            raise MissingLimbModelAttributeError(str(e))

    def get_value_or_default(self, attribute_model: CustomAttribute) -> Any:
        """
        Get the attribute's value from the MayaLimbModel, unless the attribute
        is missing, in which case the default value from LimbSettings will
        be returned.
        Args:
            attribute_model: attribute models instance.

        Returns:
            value.
        """
        try:
            value = self.get_value(attribute_model)
        except MissingLimbModelAttributeError:
            self.add(attribute_model)
            value = self.get_value(attribute_model)
        return value

    @unlock_limb_model
    def set(self, attr_name: str, value: Any):
        """
        Set self.pymel_limbs's attribute with given attr_name to given value.
        Args:
            attr_name: name of a PymelLimb attribute
            value: new value of the attribute
        """
        # Setting side differently than the rest
        if attr_name == AttributeRegistry.SIDE:
            check_type(value, str, 'value')
            value = value.capitalize()
            self.set_side(value, lock=True)
        elif attr_name == AttributeRegistry.TYPE:
            check_type(value, str, 'value')
            self.set_type(value, lock=True)
        else:
            attr = self.get(attr_name)

            # IMPORTANT - Set only non-connected attributes
            connections = pm.listConnections(attr, d=False, s=True, p=True)
            if not connections:
                attr.set(lock=False)
                attr.set(value, lock=True)

    def set_model_position(self, position=None):
        default_position = self.limb.get_default_local_position()
        local_position = position if position else default_position
        self.limb.model.t.set(*local_position)

    def matches_type(self, limb_type) -> bool:
        return self.type == limb_type.lower()

    def matches_label(self, label) -> bool:
        return self.limb_label == label.lower()

    def matches_side(self, side) -> bool:
        return side is None or self.side == side

    def matches_increment(self, increment) -> bool:
        return increment is None or self.increment == increment

    def matches_namespace(self, namespace) -> bool:
        return namespace is None or self.limb.namespace == namespace
