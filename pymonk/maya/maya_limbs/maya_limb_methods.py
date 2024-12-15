from typing import Dict, Any, Optional

import pymel.core as pm
from pymel.core.nodetypes import Transform

from smks_core.logging import LOGGER
from smks_core.maya.nodes.attributes.custom_attribute import CustomAttribute
from smks_core.maya.nodes.attributes.set.cmds import set_attribute_value
from smks_core.pymonk.enums.pymonk_enum import PymonkEnum
from smks_core.pymonk.exceptions import (MissingLimbModelAttributeError,
                                         NotDeletedError)
from smks_core.pymonk.limbs.settings.limb_settings import LimbSettings
from smks_core.pymonk.maya.limb_attributes import LimbAttribute
from smks_core.pymonk.maya.builders.limb_initializers.limb_initializer import (
    LimbInitializer)
from smks_core.pymonk.maya.maya_limb_models.limb_model_decorators import (
    unlock_model)

from smks_core.pymonk.maya.maya_limbs.maya_limb_managers import (
    MayaLimbManagers)


class MayaLimbMethods(MayaLimbManagers):
    def initialize(self, limb_settings: LimbSettings):
        """Initialize limb from limb settings."""
        return LimbInitializer(self, limb_settings)


    def set_level_of_detail(self, level, recursive):
        """
        Set the level of detail for the display attributes of the current limb.

        Args:
            level: The level of detail.
            recursive (bool): recursion state

        Returns:
            None.

        Raises:
            ValueError: If the level is not between 1 and 3.
        """
        assert -1 < level < 3, f'Expected a level of 0, 1 or 2, got: {level}.'
        level_0_attributes = (None,)
        level_1_attributes = (LimbAttribute.BEND_ANIMS_DISPLAY,)
        level_2_attributes = (LimbAttribute.BEND_ANIMS_DISPLAY,
                              LimbAttribute.MICRO_ANIMS_DISPLAY)
        visible_attributes = (level_0_attributes, level_1_attributes,
                              level_2_attributes)[level]
        for attribute_name in level_2_attributes:
            try:
                attribute = self.attribute.get(attribute_name)
                state = attribute_name in visible_attributes
                attribute.set(state)
            except MissingLimbModelAttributeError as e:
                pass

        if recursive:
            for child in self.hierarchy.children:
                child.set_level_of_detail(level, recursive=recursive)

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
            self.attribute.set(LimbAttribute.COLOR, color)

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

    def get_switch_anim_recursive(
            self, return_limb: bool=False) -> Optional[Transform]:
        """

        Args:
            return_limb: set to True if you want to return the first
            pymel_limbs with a switch_anim instead of the switch_anim itself.

        Returns:
            item connected into given pymel_limbs's switch_anim,
            or recursively returns parent limbs' switch_anim.
        """
        switch_anim = self.elements.get_single(LimbAttribute.SWITCH_ANIM)
        # switch_anim = self.switch_anim  # TODO - change inheritance order?

        if self.is_root:
            assert not switch_anim
            return None
        if switch_anim:
            return self if return_limb else switch_anim
        return self.parent.get_switch_anim_recursive(return_limb=return_limb)
