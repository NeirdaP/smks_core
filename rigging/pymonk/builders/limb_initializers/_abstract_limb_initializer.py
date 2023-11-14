import json

import pymel.core as pm

from smks_core.logging import LOGGER
from smks_core.rigging.pymonk.limbs.maya_limbs.maya_limb_model_manager import \
    MayaLimbModelManager

from smks_core.rigging.pymonk.settings.graph_settings import (
    get_pixels_from_units, )

from smks_core.rigging.pymonk.limbs.settings.limb_exceptions import ColorError
from smks_core.rigging.pymonk.limbs.maya_limbs.model.model_attributes import (
    AttributesEnum)
from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs. \
    pymel_limb_decorators import (unlock_model, )
from smks_core.rigging.pymonk.settings.pymonk_enum import PymonkEnum


class _AbstractLimbInitializer(MayaLimbModelManager):
    @staticmethod
    def get_serialized_builder_names(conditional_builder_tuples):
        serialized_builder_names = json.dumps(conditional_builder_tuples)
        return serialized_builder_names

    def __init__(self, model, limb_settings):
        super().__init__(model=model, limb_settings=limb_settings)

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
        limb_aim_vector = tuple(model.aim_vector.get())
        if limb_aim_vector != ref_aim_vector:
            raise ValueError(f'Expected ref_aim_vector {ref_aim_vector}, '
                             f'got {limb_aim_vector}')


    def set_naming_convention_name(self, naming_convention_name):
        self.model.naming_convention_name.set(naming_convention_name)

    def set_side(self, side, lock=False):
        if side.lower() == 'explicit_center':
            side = PymonkEnum.CENTER
        self.model.side.set(lock=False)
        self.model.side.set(str(side).capitalize(), lock=lock)

    def set_color(self, color):
        if not color:
            raise ColorError(f'Expected a color name of type str, got {color}'
                             f' {type(color)}.')
        # self.pymel_limbs.side.set(lock=False)
        # self.pymel_limbs.color.set(color, lock=True)
        self.model.set_color(color)

    def set_limb_type(self, limb_type):
        self.model.set_maya_joint_type_label(limb_type)

    @property
    def limb_draw_style(self):
        return 1

    def set_draw_style(self, draw_style):
        self.model.drawStyle.set(draw_style)

    @unlock_model
    def set_attribute(self, attr_name, value):
        """
        Set self.pymel_limbs's attribute with given attr_name to given value.
        :param attr_name: name of a PymelLimb attribute
        :type attr_name: str
        :param value: new value of the attribute
        :type value: Any (bool, int, list, tuple)
        """
        # Setting side differently than the rest
        if attr_name == AttributesEnum.SIDE and isinstance(value, str):
            value = value.capitalize()
            self.set_side(value, lock=True)
        else:
            attr = self.get_attribute(attr_name)
            connections = pm.listConnections(attr, d=False, s=True, p=True)
            if not connections:
                attr.set(lock=False)
                attr.set(value, lock=True)
            else:
                LOGGER.warning(f'attr has input connections: {connections}.')

    def set_global_index(self, global_index):
        """

        Args:
            global_index:

        Returns:
            None
        """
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
