from collections import OrderedDict
from typing import Type, TypeVar, Optional, List, Any

import pymel.core as pm
from maya import cmds

from smks_core.logging import LOGGER

from smks_core.maya.naming_conventions.tools import get_convention

from smks_core.maya.naming_conventions.naming_convention import (
    NamingConvention, )
from smks_core.maya.naming_conventions.enums import SupaSides

from smks_core.pymonk.assets.maya.limbs._maya_limb_connection_manager import (
    _MayaLimbConnectionManager)
from smks_core.pymonk.assets.maya.limbs.models.maya_limb_model import (
    MayaLimbModel)
from smks_core.pymonk.assets.maya.limbs.models.attribute_registry import (
    AttributeRegistry as Ae)
from smks_core.maya.attributes.custom_attribute import \
    CustomAttribute
from smks_core.pymonk.assets.maya.limbs.settings.limb_settings import (
    LimbSettings)
from smks_core.pymonk.assets.maya.limbs.settings.limb_settings_registry import \
    LimbSettingsRegistry
from smks_core.pymonk.exceptions import (
    LimbModelMultiAttributeError, MissingLimbModelAttributeError,
    BaseGuideError)
from smks_core.pymonk.enums.pymonk_enum import PymonkEnum
from smks_core.python.math_tools import get_axis_from_vector

# Define a type variable that is bound to MayaLimbProperties or any subclass
MAYA_LIMB = TypeVar('MAYA_LIMB', bound='_MayaLimbProperties')


class _MayaLimbProperties(_MayaLimbConnectionManager):
    """
    Class that controls a Maya PymelLimb (considered a models)
    """

    def _init_limb_settings(self):
        """
        Returns: LimbSettings instance
        """
        return LimbSettingsRegistry.get_limb_settings(self.build_type,
                                                      self.type)

    def __init__(self):
        super().__init__()
        self._LIMB_TYPE: Type[MAYA_LIMB] = self.__class__

    @property
    def build_type(self):
        return self.get_attribute_value(Ae.BUILD_TYPE)

    @build_type.setter
    def build_type(self, new_build_type: str):
        LOGGER.info(f'Setting {self}\'s new_build_type: {new_build_type} ...')
        if not isinstance(new_build_type, str):
            raise ValueError('Expected a new_build_type of type str, got: '
                             f'{new_build_type} of type: '
                             f'{type(new_build_type)}.')
        self.set_attribute(Ae.BUILD_TYPE, new_build_type)

    @property
    def is_foot(self):
        if self.type == PymonkEnum.FOOT:
            return True
        return False

    @property
    def color(self):
        return self.model.color.get()

    @property
    def global_index(self) -> int:
        return self.get_attribute_value(Ae.GLOBAL_INDEX)

    @property
    def segments(self) -> int:
        return self.get_attribute_or_default_value(Ae.SEGMENTS)

    @segments.setter
    def segments(self, value: int):
        """
        :param value: new segments value
        :type value: int
        """
        # self.models.set_locked_attribute(Ae.SEGMENTS, value)
        self.set_attribute(Ae.SEGMENTS, value)

    @property
    def side(self) -> str:
        """
        Return Enum label associated with current side enum index
        :return: Side Name (Left, Right, Center, None)
        :rtype: str, unicode or None
        """
        side_attr = self.model.side
        enum_dict = side_attr.getEnums()
        current_index = side_attr.get()
        side_name = enum_dict.get(current_index)
        return side_name.lower() if side_name != 'None' else None

    @property
    def limb_sides(self) -> int:
        return self.get_attribute_value(Ae.LIMB_SIDES)

    @property
    def side_names(self) -> tuple:
        limb_sides = self.limb_sides
        if limb_sides == 1:
            side_names = (self.side, )
        elif limb_sides == 3:
            side_names = (SupaSides.EXPLICIT_CENTER, SupaSides.LEFT,
                          SupaSides.RIGHT)
        else:
            raise ValueError(f'Expected either a limb_sides value of 1 or 3, '
                             f'got {limb_sides}.')
        LOGGER.debug(f'Returning side_names: {side_names}')
        return side_names

    @property
    def increment(self) -> int:
        return self.get_attribute_value(Ae.INCREMENT)

    @increment.setter
    def increment(self, value):
        # self.models.set_locked_attribute(Ae.INCREMENT, value)
        self.set_attribute(Ae.INCREMENT, value)

    @property
    def label(self) -> Optional[str]:
        """
        Returns: <core_name><increment>
        """
        if self.model is None:
            return None
        type_attr = f'{self.model}.otherType'

        LOGGER.info(f'Returning type_attr: {type_attr}')

        core_name = cmds.getAttr(type_attr)
        LOGGER.info(f'core_name: {core_name}')

        if not isinstance(core_name, str):
            raise TypeError(f'Expected value of type str, got: {core_name} of '
                            f'type: {type(core_name)}.')

        increment = self.increment
        increment = str(increment) if increment else ''
        return f'{core_name}{increment}'

    @property
    def nice_name(self) -> str:
        """
        Returns: <side>_<label>
        """
        return f'{self.side}_{self.label}'

    @property
    def radius_attr(self) -> pm.Attribute:
        return self.get_attribute(Ae.RADIUS)

    @property
    def radius(self) -> float:
        return self.get_attribute_value(Ae.RADIUS)

    @property
    def parent_radius(self) -> float:
        return self.parent.radius

    @property
    def direction(self) -> tuple:
        return self.get_attribute_or_default_value(Ae.DIRECTION)

    @direction.setter
    def direction(self, value):
        # self.models.set_locked_attribute(Ae.DIRECTION, value)
        self.set_attribute(Ae.DIRECTION, value)

    @property
    def up_direction(self) -> tuple:
        return self.get_attribute_or_default_value(Ae.UP_DIRECTION)

    @up_direction.setter
    def up_direction(self, value):
        # self.models.set_locked_attribute(Ae.UP_DIRECTION, value)
        self.set_attribute(Ae.UP_DIRECTION, value)


    @property
    def length(self) -> float:
        return self.get_attribute_or_default_value(Ae.LENGTH)

    @length.setter
    def length(self, value):
        # self.models.set_locked_attribute(Ae.LENGTH, value)
        self.set_attribute(Ae.LENGTH, value)


    @property
    def graph_position(self) -> tuple:
        return self.get_attribute_or_default_value(Ae.GRAPH_POSITION)

    @graph_position.setter
    def graph_position(self, value):
        # self.models.set_locked_attribute(Ae.GRAPH_POSITION, value)
        self.set_attribute(Ae.GRAPH_POSITION, value)

    @property
    def graph_offset(self) -> tuple:
        return self.get_attribute_or_default_value(Ae.GRAPH_OFFSET)

    @graph_offset.setter
    def graph_offset(self, value):
        # self.models.set_locked_attribute(Ae.GRAPH_OFFSET, value)
        self.set_attribute(Ae.GRAPH_OFFSET, value)


    @property
    def graph_direction(self) -> tuple:
        return self.get_attribute_or_default_value(Ae.GRAPH_DIRECTION)

    @graph_direction.setter
    def graph_direction(self, value):
        # self.models.set_locked_attribute(Ae.GRAPH_DIRECTION, value)
        self.set_attribute(Ae.GRAPH_DIRECTION, value)

    @property
    def secondary_graph_direction(self) -> tuple:
        return self.get_attribute_or_default_value(
                Ae.SECONDARY_GRAPH_DIRECTION)

    @property
    def add_fk_attr(self) -> pm.Attribute:
        return self.get_attribute(Ae.ADD_FK)

    @property
    def add_ik_attr(self) -> pm.Attribute:
        return self.get_attribute(Ae.ADD_IK)

    @property
    def add_fk(self) -> bool:
        return self.get_attribute_or_default_value(Ae.ADD_FK)

    @property
    def add_ik(self) -> bool:
        return self.get_attribute_or_default_value(Ae.ADD_IK)

    @property
    def add_ribbon(self) -> bool:
        return self.get_attribute_or_default_value(Ae.ADD_RIBBON)

    @property
    def add_ik_spline(self) -> bool:
        return self.get_attribute_or_default_value(Ae.ADD_IK_SPLINE)

    @property
    def naming_convention_name(self) -> str:
        return self.model.naming_convention_name.get()

    @property
    def naming_convention(self) -> NamingConvention:
        return get_convention(self.naming_convention_name)

    @property
    def follower_models(self) -> list:
        try:
            return  self.get_elements(Ae.FOLLOWERS)
        except LimbModelMultiAttributeError:
            return []

    @property
    def followers(self) -> list:
        return list(map(self._LIMB_TYPE, self.follower_models))

    @property
    def leader_model(self) -> MayaLimbModel:
        return self.get_element(Ae.LEADER)

    @property
    def leader(self) -> Optional[MAYA_LIMB]:
        if self.leader_model:
            return self._LIMB_TYPE(self.leader_model)
        return None

    @property
    def fk_attr(self) -> pm.Attribute:
        return self.get_attribute(Ae.FK)

    @property
    def ik_attr(self) -> pm.Attribute:
        return self.get_attribute(Ae.IK)

    @property
    def ik_anim_attr(self) -> pm.Attribute:
        input_connections = pm.listConnections(self.ik_attr, p=True, s=True,
                                               d=False)
        if not input_connections:
            return self.ik_attr

        assert len(input_connections) == 1, ('Expected only one connection, '
                                             'got {input_connections}.')
        leader_attr = pm.PyNode(input_connections[0])
        LOGGER.warning(f'self.ik_attr ({self.ik_attr}) has incoming '
                       f'connections. Returning leader_attr ({leader_attr}) '
                       f'instead.')
        return leader_attr

    @property
    def options_table(self) -> OrderedDict:
        return OrderedDict([(Ae.FK, self.add_fk),
                            (Ae.IK, self.add_ik),
                            (Ae.RIBBON, self.add_ribbon),
                            (Ae.IK_SPLINE, self.add_ik_spline)])

    @property
    def options(self) -> object:
        return self.options_table.values()

    @property
    def true_options(self) -> dict:
        """
        Returns: dict with only the limb options that are set to True.
        """
        true_options = {key: value for key, value
                        in self.options_table.items() if value is True}
        return true_options

    @property
    def sub_parts(self) -> OrderedDict:
        """
        Return the actual sub parts that emanates from the true_options.
        For instance when Ribbon is True, then both leader and follower
        controllers are to be created which represents two separated types of
        sub parts.
        :return: dict of sub parts, based on true_options.
        :rtype: OrderedDict
        """
        sub_parts = OrderedDict()
        true_options = self.true_options
        for key, value in true_options.items():
            if key in (Ae.RIBBON, Ae.IK_SPLINE):
                if value:
                    sub_parts[Ae.BEND] = self.bend_anims
                    sub_parts[Ae.BEND_EXTREME] = self.bend_extreme_anims
                    sub_parts[Ae.MICRO] = self.micro_anims
            elif key == Ae.FK and value:
                sub_parts[key] = self.fk_anims
            elif key == Ae.IK and value:
                sub_parts[key] = self.ik_anims
        return sub_parts

    @property
    def guide_sub_parts(self) -> tuple:
        """
        Return the actual sub parts that emanates from the true_options.
        For instance when Ribbon is True, then both leader and follower
        controllers are to be created which represents two separated types of
        sub parts.
        :return: dict of sub parts, based on true_options.
        :rtype: OrderedDict
        """
        return 'guides', 'guide_jnts'

    #  __          __   ___  __
    # / _` |  | | |  \ |__  /__`
    # \__> \__/ | |__/ |___ .__/
    @property
    def guides_grp(self) -> pm.nt.Transform:
        return self.root.get_element(Ae.GUIDES_GRP)

    @property
    def up_guide(self) -> pm.nt.Transform:
        return self.get_element(Ae.UP_GUIDE)

    @property
    def tip_guide(self) -> pm.nt.Transform:
        return self.get_element(Ae.TIP_GUIDE)

    @property
    def guides(self) -> list:
        return self.get_elements(Ae.GUIDES)

    @property
    def guide_joints(self) -> list:
        return self.get_elements(Ae.GUIDE_JOINTS)

    @property
    def base_guide(self) -> pm.nt.Transform:
        try:
            base_guide = self.get_element(Ae.BASE_GUIDE)
            if not base_guide:
                raise BaseGuideError(f'Limb {self} does not have any base '
                                     f'guide.')
            return base_guide
        except MissingLimbModelAttributeError as e:
            LOGGER.warning(str(e))
            raise BaseGuideError(str(e))

    @property
    def split_guides(self) -> list:
        base_guide = self.base_guide
        tip_guide = self.tip_guide
        up_guide = self.up_guide
        return [guide for guide in self.guides
                if guide not in (base_guide, tip_guide, up_guide)]

    #  __     __
    # |__) | / _`
    # |  \ | \__>
    @property
    def tip_joint(self) -> pm.nt.Transform:
        return self.get_element(Ae.TIP_JOINT)

    @property
    def fk_anims(self) -> list:
        return self.get_elements(Ae.FK_ANIMS)

    @property
    def ik_anims(self) -> list:
        return self.get_elements(Ae.IK_ANIMS)

    @property
    def bend_anims(self) -> list:
        return self.get_elements(Ae.BEND_ANIMS)

    @property
    def bend_extreme_anims(self) -> list:
        return self.get_elements(Ae.BEND_EXTREME_ANIMS)

    @property
    def micro_anims(self) -> list:
        return self.get_elements(Ae.MICRO_ANIMS)

    @property
    def anims(self) -> list:
        anims = []
        for anim_group in (self.fk_anims,
                           self.ik_anims,
                           self.bend_anims,
                           self.bend_extreme_anims,
                           self.micro_anims):
            if anim_group:
                anims += anim_group
        return anims

    @property
    def leader_anims(self) -> list:
        # return self.get_elements(Ae.LEADER_ANIMS)
        bend_extreme_anims = self.bend_extreme_anims
        bend_anims = self.bend_anims
        if not bend_extreme_anims and not bend_anims:
            return []
        leader_anims = list(bend_anims)
        extreme_amount = len(bend_extreme_anims)
        assert extreme_amount == 2, (
            f'Expected 2 extreme bend anims, got {extreme_amount}: '
            f'{bend_extreme_anims}.')
        leader_anims.insert(0, bend_extreme_anims[0])
        leader_anims.append(bend_extreme_anims[-1])
        return leader_anims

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
        return self.get_attribute_value(Ae.AIM_VECTOR)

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
        return self.get_attribute_value(Ae.UP_VECTOR)

    @property
    def abs_up_vector(self) -> List[int]:
        """
        Returns:
            [1, 0, 0], [0, 1, 0] or [0, 0, 1]
        """
        return [abs(_) for _ in self.up_vector]

    @property
    def fk(self):
        return self.fk_attr.get()

    @fk.setter
    def fk(self, state):
        self.ik_attr.set(1 - state)

    @property
    def ik(self):
        return self.ik_attr.get()

    @ik.setter
    def ik(self, state):
        try:
            self.ik_attr.set(state)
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
    def ik_joints(self):
        return self.get_elements(Ae.IK_JOINTS)

    @property
    def ik_base_anim(self):
        return self.get_element(Ae.IK_BASE_ANIM)

    @property
    def ik_base_snap(self):
        return self.get_element(Ae.IK_BASE_SNAP)

    @property
    def fk_pv(self):
        return self.get_element(Ae.FK_PV)

    @property
    def ik_pv(self):
        return self.get_element(Ae.IK_PV_ANIM)

    @property
    def auto_mirror(self):
        return self.get_attribute_value(Ae.AUTO_MIRROR)

    @property
    def limb_settings(self):
        if not self._limb_settings:
            self._limb_settings = self._init_limb_settings()
            self.update_from_current_settings(self._limb_settings)
        return self._limb_settings

    @limb_settings.setter
    def limb_settings(self, limb_settings):
        if not isinstance(limb_settings, LimbSettings):
            raise TypeError(f'Expected settings of type LimbSettings, got: '
                            f'{limb_settings} of type {type(limb_settings)}.')
        self._limb_settings = limb_settings

    def get_children(self, recursive=False) -> tuple:
        children = self.children
        if not recursive:
            return children
        if children:
            for child in children:
                children += child.get_children(recursive=recursive)
        return children

    def get_axis_units(self, absolute_graph_direction):
        """
        :param absolute_graph_direction: 1 for graph direction, 0 if not.
        :type absolute_graph_direction: int
        :return: amount of units based on limb settings such as amount of anim
        controllers, guides, or segments.
        :rtype: int
        """
        assert absolute_graph_direction in (0, 1), (
            f'Expected either 0 or 1 as graph_direction, got: '
            f'{absolute_graph_direction}.')
        if absolute_graph_direction:
            if self.anims:
                anims_amount = max(len(self.fk_anims),
                                   len(self.ik_anims),
                                   len(self.bend_anims),
                                   len(self.bend_extreme_anims),
                                   len(self.micro_anims))
                return anims_amount

            # if self.guides:
            #     guides_amount = len(self.guides)
            #     return guides_amount
            return self.segments
        else:
            options_sum = max(len(self.sub_parts), 1)
            return options_sum

    def get_guide_axis_units(self, absolute_graph_direction):
        """
        :param absolute_graph_direction: 1 for graph direction, 0 if not.
        :type absolute_graph_direction: int
        :return: amount of units based on limb settings such as amount of anim
        controllers, guides, or segments.
        :rtype: int
        """
        assert absolute_graph_direction in (0, 1), (
            f'Expected either 0 or 1 as graph_direction, got: '
            f'{absolute_graph_direction}.')
        if absolute_graph_direction:
            if self.guides:
                guides_amount = max(len(self.guides),
                                   len(self.guide_joints))
                return guides_amount

            # if self.guides:
            #     guides_amount = len(self.guides)
            #     return guides_amount
            return self.segments
        else:
            options_sum = max(len(self.guide_sub_parts), 1)
            return options_sum

    def get_x_units(self):
        return self.get_axis_units(abs(self.graph_direction_x))

    def get_y_units(self):
        return self.get_axis_units(abs(self.graph_direction_y))

    def get_x_guide_units(self):
        return self.get_guide_axis_units(abs(self.graph_direction_x))

    def get_y_guide_units(self):
        return self.get_guide_axis_units(abs(self.graph_direction_y))

    #
    #  /\  |\ | |  |\/|
    # /~~\ | \| |  |  |
    #
    def update_from_current_settings(self, limb_settings: LimbSettings):
        """
        Update given limb_settings from self's settings.
        Args:
            limb_settings:
        """
        for attr in Ae.USER_SETTINGS:
            value = self.get_attribute_value(attr)
            setattr(limb_settings, attr, value)

    def apply_settings_dict(self, settings_dict: dict):
        for attribute_name, value in settings_dict.items():
            try:
                self.set_attribute(attribute_name, value)
            except MissingLimbModelAttributeError as e:
                LOGGER.warning(str(e))

        # color is not stored and has to be updated from side value (if any).
        side = settings_dict.pop('side', None)
        if side:
            color = PymonkEnum.SIDE_TO_COLOR.get(side)
            self.set_attribute('color', color)

        # self.set_name()

    def get_attribute_or_default_value(self,
                                       attribute_model: CustomAttribute) -> Any:
        """
        Get the attribute's value from the MayaLimbModel, unless the attribute
        is missing, in which case the default value from LimbSettings will
        be returned.
        Args:
            attribute_model: attribute models instance.

        Returns:

        """
        LOGGER.info('Getting attribute or default value from '
                    f'attribute_model: {attribute_model}')
        try:
            value = self.get_attribute_value(attribute_model)
        except MissingLimbModelAttributeError:
            self.add_limb_attribute(attribute_model)
            value = self.get_attribute_value(attribute_model)
        LOGGER.info(f'value: {value}')
        return value

    def get_guides_for_placement(self) -> list:
        """
        Returns:
            Guides in a specific order for placement accuracy (base needs to
            be placed first, then tip, then up, so that split guide can
            finally be placed on the proper plane).
        """
        return [self.base_guide, self.tip_guide,
                self.up_guide] + self.split_guides
