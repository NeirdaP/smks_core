import json

import pymel.core as pm

from smks_core.logging import LOGGER, SPACE

from smks_core.rigging.pymonk.settings.graph_settings import (
    get_pixels_from_units, )

from smks_core.rigging.pymonk.limbs.settings.limb_exceptions import ColorError
from smks_core.rigging.pymonk.limbs.maya_limbs.model.model_attributes import (
    AttributesEnum)
from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.\
    pymel_limb_decorators import unlock_pymel_limb
from smks_core.rigging.pymonk.settings.pymonk_enum import PymonkEnum


class _AbstractLimbInitializer(object):
    @staticmethod
    def get_serialized_builder_names(conditional_builder_tuples):
        LOGGER.info(f'conditional_builder_tuples: {conditional_builder_tuples}')
        for _tuple in conditional_builder_tuples:
            LOGGER.info(f'    {_tuple}')
        serialized_builder_names = json.dumps(conditional_builder_tuples)
        LOGGER.info(f'serialized_builder_names: {serialized_builder_names}')
        return serialized_builder_names

    def __init__(self, pymel_limb, limb_settings):
        super().__init__()
        LOGGER.debug(f'limb_settings.aim_vector: {limb_settings.aim_vector}')
        LOGGER.debug(f'limb_settings.up_vector: {limb_settings.up_vector}')
        self._pymel_limb = pymel_limb
        self._limb_settings = limb_settings

        self.set_naming_convention_name(limb_settings.naming_convention_name)
        self.set_color(limb_settings.color)
        self.set_limb_type(limb_settings.limb_type)
        self.set_draw_style(self.limb_draw_style)
        self.set_global_index(limb_settings.global_index)
        self.set_limb_sides(limb_settings.limb_sides)
        self.set_graph_position(limb_settings.graph_position)

        self.set_guide_builder_names(limb_settings.conditional_guide_builders)
        self.set_mod_builder_names(limb_settings.conditional_mod_builders)
        self.set_rig_builder_names(limb_settings.conditional_rig_builders)

        for attr_name in AttributesEnum.LIMB_SETTINGS:
            value = limb_settings.__dict__.get(attr_name)
            if value is None:
                raise ValueError(f'Expected a value from '
                                 f'limb_settings.__dict__.get({attr_name}), '
                                 f'got: {value}.')
            if attr_name == AttributesEnum.GRAPH_OFFSET:
                value = get_pixels_from_units(value)
            self.set_attribute(attr_name, value)
        self.set_radius(limb_settings.radius)
        # pymel_limbs.set_name()

        # check aim vector
        ref_aim_vector = tuple(limb_settings.aim_vector)
        limb_aim_vector = tuple(pymel_limb.aim_vector.get())
        if limb_aim_vector != ref_aim_vector:
            raise ValueError(f'Expected ref_aim_vector {ref_aim_vector}, '
                             f'got {limb_aim_vector}')


    def set_naming_convention_name(self, naming_convention_name):
        self.pymel_limb.naming_convention_name.set(naming_convention_name)

    def set_side(self, side, lock=False):
        LOGGER.debug(f'side: {side}')
        if side.lower() == 'explicit_center':
            side = PymonkEnum.CENTER
        LOGGER.debug(f'side: {side}')
        self.pymel_limb.side.set(lock=False)
        self.pymel_limb.side.set(str(side).capitalize(), lock=lock)

    def set_color(self, color):
        LOGGER.debug(f'Setting color {color}...')
        if not color:
            raise ColorError(f'Expected a color name of type str, got {color}'
                             f' {type(color)}.')
        # self.pymel_limbs.side.set(lock=False)
        # self.pymel_limbs.color.set(color, lock=True)
        self.pymel_limb.set_color(color)

    def set_limb_type(self, limb_type):
        self.pymel_limb.set_maya_joint_type_label(limb_type)

    @property
    def limb_draw_style(self):
        return 1

    @property
    def pymel_limb(self):
        return self._pymel_limb

    @property
    def limb_settings(self):
        return self._limb_settings

    def set_draw_style(self, draw_style):
        self.pymel_limb.drawStyle.set(draw_style)

    @unlock_pymel_limb
    def set_attribute(self, attr_name, value):
        """
        Set self.pymel_limbs's attribute with given attr_name to given value.
        :param attr_name: name of a PymelLimb attribute
        :type attr_name: str
        :param value: new value of the attribute
        :type value: Any (bool, int, list, tuple)
        """
        LOGGER.debug(f'Setting {self}.{attr_name} to {value}...')
        # Setting side differently than the rest
        if attr_name == AttributesEnum.SIDE and isinstance(value, str):
            LOGGER.debug(f'Turning side {value} into...')
            value = value.capitalize()
            LOGGER.debug(f'{SPACE}{value}.')
            self.set_side(value, lock=True)
        else:
            attr = self.pymel_limb.get_attribute(attr_name)
            LOGGER.debug(f'{SPACE}Setting attr {attr}\'s value: {value}.')
            connections = pm.listConnections(attr, d=False, s=True, p=True)
            if not connections:
                attr.set(lock=False)
                attr.set(value, lock=True)
                LOGGER.debug(f'{SPACE}attr: {attr}.')
                LOGGER.debug(f'{SPACE}attr.get(): {attr.get()}.')
            else:
                LOGGER.warning(f'attr has input connections: {connections}.')

    def set_global_index(self, global_index):
        """

        Args:
            global_index:

        Returns:
            None
        """
        LOGGER.debug(f'Setting global_index {global_index} to self.pymel_limbs '
                     f'{self.pymel_limb}...')
        if global_index is None:
            raise ValueError(f'Expected a global_index of type int, got '
                             f'{global_index}')
        self.set_attribute(AttributesEnum.GLOBAL_INDEX, global_index)

    def set_limb_sides(self, limb_sides):
        """

        Args:
            limb_sides:

        Returns:
            None
        """
        LOGGER.debug(f'Setting limb_sides {limb_sides} to self.pymel_limbs '
                     f'{self.pymel_limb}...')
        if limb_sides not in (1, 3):
            raise ValueError(f'Expected a limb_sides of either 1 or 3, got '
                             f'{limb_sides}')
        self.set_attribute(AttributesEnum.LIMB_SIDES, limb_sides)

    def set_radius(self, radius):
        self.set_attribute('radius', radius)

    def set_graph_position(self, graph_position):
        self.set_attribute(AttributesEnum.GRAPH_POSITION, graph_position)

    def set_guide_builder_names(self, names):
        serialized_builder_names = self.get_serialized_builder_names(names)
        self.set_attribute(AttributesEnum.GUIDE_BUILDER_NAMES,
                           serialized_builder_names)

    def set_mod_builder_names(self, names):
        serialized_builder_names = self.get_serialized_builder_names(names)
        self.set_attribute(AttributesEnum.MOD_BUILDER_NAMES,
                           serialized_builder_names)

    def set_rig_builder_names(self, names):
        serialized_builder_names = self.get_serialized_builder_names(names)
        self.set_attribute(AttributesEnum.RIG_BUILDER_NAMES,
                           serialized_builder_names)
