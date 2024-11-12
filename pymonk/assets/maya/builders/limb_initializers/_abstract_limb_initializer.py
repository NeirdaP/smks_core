import pymel.core as pm
from maya import cmds

from smks_core.logging import LOGGER

from smks_core.pymonk.assets.maya.limbs.maya_limb_model_manager import (
    MayaLimbModelManager)
from smks_core.pymonk.assets.maya.limbs.settings.limb_settings import \
    LimbSettings
from smks_core.pymonk.exceptions import MissingLimbModelAttributeError

from smks_core.pymonk.settings.graph_settings import get_pixels_from_units

from smks_core.pymonk.assets.maya.limbs.settings.limb_exceptions import (
    ColorError)
from smks_core.pymonk.assets.maya.limbs.models.attribute_registry import (
    AttributeRegistry as Ae)
from smks_core.pymonk.assets.maya.limbs.models.limb_model_decorators import (
    unlock_model)


class _AbstractLimbInitializer(MayaLimbModelManager):
    def __init__(self, model, limb_settings: LimbSettings):
        super().__init__(model=model, limb_settings=limb_settings)

        self.set_naming_convention_name(limb_settings.naming_convention_name)
        self.set_color(limb_settings.color)
        self.set_limb_label(limb_settings.get_limb_label())
        self.set_build_type(limb_settings.get_build_type())
        self.set_draw_style(self.limb_draw_style)
        self.set_global_index(limb_settings.global_index)
        self.set_limb_sides(limb_settings.limb_sides)
        self.set_graph_position(limb_settings.graph_position)

        # TODO - Remove (Replaced with build_type attribute) ###
        # self.set_guide_builder_names(limb_settings.conditional_guide_builders)
        # self.set_mod_builder_names(limb_settings.conditional_mod_builders)
        # self.set_rig_builder_names(limb_settings.conditional_rig_builders)
        # self.set_post_rig_builder_names(
        #     limb_settings.conditional_post_rig_builders)
        # TODO - Remove ###

        for attr_name in Ae.LIMB_SETTINGS:
            value = limb_settings.__dict__.get(attr_name)
            if value is None:
                raise ValueError(f'Expected a value from '
                                 f'limb_settings.__dict__.get({attr_name}), '
                                 f'got: {value}.')
            if attr_name == Ae.GRAPH_OFFSET:
                value = get_pixels_from_units(value)
            try:
                self.set_attribute(attr_name, value)
            except MissingLimbModelAttributeError as e:
                raise MissingLimbModelAttributeError(
                    f'{str(e)}. Please make sure to add it to the '
                    f'AttributesEnum.LIMB_SETTINGS.')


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

    def set_color(self, color):
        if not color:
            raise ColorError(f'Expected a color name of type str, got {color}'
                             f' {type(color)}.')
        # self.pymel_limbs.side.set(lock=False)
        # self.pymel_limbs.color.set(color, lock=True)
        self.model.set_color(color)

    def set_limb_label(self, limb_type):
        self.model.set_maya_joint_type_label(limb_type)

    @unlock_model
    def set_build_type(self, build_type: str):
        # self.set_attribute(Ae.BUILD_TYPE, build_type)
        attr = f'{self.model}.{Ae.BUILD_TYPE}'
        cmds.setAttr(attr, lock=False)
        cmds.setAttr(attr, build_type, type='string', lock=True)

    @property
    def limb_draw_style(self):
        return 1

    def set_draw_style(self, draw_style):
        self.model.drawStyle.set(draw_style)

    @unlock_model
    def _set_attribute(self, attr_name, value):
        """
        Set self.pymel_limbs's attribute with given attr_name to given value.
        :param attr_name: name of a PymelLimb attribute
        :type attr_name: str
        :param value: new value of the attribute
        :type value: Any (bool, int, list, tuple)
        """
        # Setting side differently than the rest
        if attr_name == Ae.SIDE and isinstance(value, str):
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
        self.set_attribute(Ae.GLOBAL_INDEX, global_index)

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
        self.set_attribute(Ae.LIMB_SIDES, limb_sides)
