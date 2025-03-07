from smks_core.src.pymonk.limbs.base_limb_extension import BaseLimbExtension

from smks_core.src.pymonk.limbs.settings.limb_settings import LimbSettings
from smks_core.src.pymonk.exceptions.limb_models import (
    MissingLimbModelAttributeError)
from smks_core.src.pymonk.settings.enums import (LimbNodeSetting,
                                                 GraphicsSceneSetting)

from smks_core.src.pymonk.maya.limb_attributes import LimbAttribute
from smks_core.src.pymonk.settings.utils import get_pixels_from_units
from smks_core.src.python.maths.vectors.data_formats import Vector2


class LimbInitializer(BaseLimbExtension):
    def __init__(self, limb, limb_settings: LimbSettings):
        super().__init__(limb)
        self._settings = limb_settings
        limb.naming_convention_name = limb_settings.naming_convention_name
        limb.color = limb_settings.color
        limb.limb_label = limb_settings.get_limb_label()
        limb.build_type = limb_settings.get_build_type()
        limb.draw_style = self.limb_draw_style
        limb.global_index = limb_settings.global_index
        limb.limb_sides = limb_settings.limb_sides
        limb.graph_position = limb_settings.graph_position
        limb.radius = limb_settings.radius

        for attr_name in LimbAttribute.LIMB_SETTINGS:
            value = limb_settings.__dict__.get(attr_name)
            if value is None:
                raise ValueError(f'Expected a value from '
                                 f'limb_settings.__dict__.get({attr_name}), '
                                 f'got: {value}.')
            if attr_name == LimbAttribute.GRAPH_OFFSET:
                value = get_pixels_from_units(
                        value, factor=GraphicsSceneSetting.GRID_UNIT)
            try:
                limb.attribute.set(attr_name, value)
            except MissingLimbModelAttributeError as e:
                raise MissingLimbModelAttributeError(
                        f'{str(e)}. Please make sure to add it to the '
                        f'AttributesEnum.LIMB_SETTINGS.')

        # check aim vector
        self.check_aim_vector(limb, limb_settings)

    @staticmethod
    def check_aim_vector(limb, limb_settings):
        """
        TODO - To Remove Later
        Args:
            limb:
            limb_settings:

        Returns:

        """
        ref_aim_vector = tuple(limb_settings.aim_vector)
        limb_aim_vector = tuple(limb.aim_vector)
        if limb_aim_vector != ref_aim_vector:
            raise ValueError(f'Expected ref_aim_vector {ref_aim_vector}, '
                             f'got {limb_aim_vector}')

    def set_naming_convention_name(self, naming_convention_name):
        self.limb.model.naming_convention_name.set(naming_convention_name)

    def set_limb_label(self, limb_type):
        self.limb.model.set_maya_joint_type_label(limb_type)

    @property
    def settings(self) -> LimbSettings:
        return self._settings

    @property
    def limb_draw_style(self):
        return 1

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
        self.limb.set_attribute(LimbAttribute.GLOBAL_INDEX, global_index)
