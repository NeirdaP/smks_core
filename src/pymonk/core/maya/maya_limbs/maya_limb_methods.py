from typing import Dict, Any

from smks_core.src.logging.singletons import LOGGER
from smks_core.src.maya.nodes.attributes.custom_attribute import CustomAttribute
from smks_core.src.maya.nodes.attributes.set.cmds import set_attribute_value
from smks_core.src.pymonk.core.enums.pymonk_enum import PymonkEnum
from smks_core.src.pymonk.core.exceptions.limb_models import (
    MissingLimbModelAttributeError)
from smks_core.src.pymonk.core.limbs.settings.limb_settings import LimbSettings
from smks_core.src.pymonk.core.maya.limbs.attributes.limb_attributes import LimbAttribute
from smks_core.src.pymonk.core.maya.builders.limb_initializers.limb_initializer import LimbInitializer
from smks_core.src.pymonk.core.maya.maya_limb_models.decorators import (
    unlock_model)
from smks_core.src.pymonk.core.maya.maya_limbs.maya_limb_managers import \
    MayaLimbManagers


class MayaLimbMethods(MayaLimbManagers):
    def initialize(self, limb_settings: LimbSettings):
        """Initialize limb from limb settings."""
        return LimbInitializer(self, limb_settings)

    @unlock_model
    def set_model_attribute_value(self, attribute_name: str, value):
        set_attribute_value(f'{self.model}.{attribute_name}', value)

    def apply_settings_dict(self, settings_dict: Dict[CustomAttribute, Any]):
        for attribute_name, value in settings_dict.items():
            try:
                self.attribute.set(attribute_name, value)
            except MissingLimbModelAttributeError as e:
                LOGGER.warning(str(e))

        # color is not stored and has to be updated from side value (if any).
        side = settings_dict.pop(LimbAttribute.SIDE, None)
        if side:
            color = PymonkEnum.SIDE_TO_COLOR.get(side)
            self.attribute.set(LimbAttribute.COLOR, color.value)

    def add_and_set(self, custom_attribute: CustomAttribute):
        """
        Set model attribute corresponding to custom_attribute, or add it
        first if necessary.
        Args:
            custom_attribute:
        """
        try:
            attr = self.attribute.get(custom_attribute)
        except MissingLimbModelAttributeError as e:
            LOGGER.warning(f'{e}')
            attr = self.attribute.add(custom_attribute)
        attr = self.attribute.set(custom_attribute)
