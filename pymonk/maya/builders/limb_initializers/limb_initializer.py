import pymel.core as pm
from maya import cmds

from smks_core.logging import LOGGER
from smks_core.pymonk.limbs.base_limb_extension import BaseLimbExtension

from smks_core.pymonk.limbs.settings.limb_settings import LimbSettings
from smks_core.pymonk.exceptions import MissingLimbModelAttributeError

from smks_core.pymonk.settings.graph_settings import get_pixels_from_units

from smks_core.pymonk.maya.attribute_registry import AttributeRegistry
from smks_core.pymonk.maya.limb_model_decorators import unlock_model


class LimbInitializer(BaseLimbExtension):
    def __init__(self, limb, limb_settings: LimbSettings):
        super().__init__(limb)
        limb.attribute.naming_convention_name = limb_settings.naming_convention_name
        limb.attribute.color = limb_settings.color
        limb.attribute.limb_label = limb_settings.get_limb_label()
        limb.attribute.build_type = limb_settings.get_build_type()
        limb.attribute.draw_style = self.limb_draw_style
        limb.attribute.global_index = limb_settings.global_index
        limb.attribute.limb_sides = limb_settings.limb_sides
        limb.attribute.graph_position = limb_settings.graph_position
        limb.attribute.radius = limb_settings.radius

        for attr_name in AttributeRegistry.LIMB_SETTINGS:
            value = limb_settings.__dict__.get(attr_name)
            if value is None:
                raise ValueError(f'Expected a value from '
                                 f'limb_settings.__dict__.get({attr_name}), '
                                 f'got: {value}.')
            if attr_name == AttributeRegistry.GRAPH_OFFSET:
                value = get_pixels_from_units(value)
            try:
                limb.attribute.set(attr_name, value)
            except MissingLimbModelAttributeError as e:
                raise MissingLimbModelAttributeError(
                        f'{str(e)}. Please make sure to add it to the '
                        f'AttributesEnum.LIMB_SETTINGS.')

        # check aim vector
        ref_aim_vector = tuple(limb_settings.aim_vector)
        limb_aim_vector = tuple(limb.model.aim_vector.get())
        if limb_aim_vector != ref_aim_vector:
            raise ValueError(f'Expected ref_aim_vector {ref_aim_vector}, '
                             f'got {limb_aim_vector}')

    def set_naming_convention_name(self, naming_convention_name):
        self.limb.model.naming_convention_name.set(naming_convention_name)

    def set_limb_label(self, limb_type):
        self.limb.model.set_maya_joint_type_label(limb_type)

    @unlock_model
    def set_build_type(self, build_type: str):
        # self.set_attribute(Ae.BUILD_TYPE, build_type)
        attr = f'{self.limb.model}.{AttributeRegistry.BUILD_TYPE}'
        cmds.setAttr(attr, lock=False)
        cmds.setAttr(attr, build_type, type='string', lock=True)

    @property
    def limb_draw_style(self):
        return 1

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
        if attr_name == AttributeRegistry.SIDE and isinstance(value, str):
            value = value.capitalize()
            self.limb.attribute.set_side(value, lock=True)
        else:
            attr = self.limb.attribute.get_attribute(attr_name)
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
        self.limb.set_attribute(AttributeRegistry.GLOBAL_INDEX, global_index)
