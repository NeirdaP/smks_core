import json

import pymel.core as pm

from smks_core.src.maya.nodes.attributes.custom_attribute import CustomAttribute
from smks_core.src.maya.nodes.attributes.utils import delete_attr

from smks_core.src.pymonk.core.limbs.base_limb_extension import BaseLimbExtension

from smks_core.src.pymonk.core.maya.limbs.attributes.limb_attributes import LimbAttribute
from smks_core.src.pymonk.core.maya.maya_limb_models.decorators import (
    unlock_model)


class _MayaLimbAttributeManager(BaseLimbExtension):
    """
    Class that controls a Maya PymelLimb's hierarchy (considered a models)
    """
    def add_attribute(self, attribute_model: CustomAttribute) -> pm.Attribute:
        """
        Add a new attribute to the MayaLimbModel. New attribute's type
        depends on given attribute_model's properties.
        Args:
            attribute_model:

        Returns:
            pymel instance of an attribute
        """
        self.limb.attribute.add(attribute_model)
        return self.limb.attribute.get(attribute_model)

    def __init__(self, limb):
        super().__init__(limb)
        self._limb_settings = None

    def set_radius(self, radius: float):
        self.limb.set_attribute('radius', radius)

    @staticmethod
    def get_serialized_builder_names(conditional_builder_tuples):
        serialized_builder_names = json.dumps(conditional_builder_tuples)
        return serialized_builder_names

    def set_guide_builder_names(self, names):
        serialized_builder_names = self.get_serialized_builder_names(names)
        self.limb.set_attribute(LimbAttribute.GUIDE_BUILDER_NAMES,
                                serialized_builder_names)

    def set_mod_builder_names(self, names):
        serialized_builder_names = self.get_serialized_builder_names(names)
        self.limb.set_attribute(LimbAttribute.MOD_BUILDER_NAMES,
                                serialized_builder_names)

    def set_rig_builder_names(self, names):
        serialized_builder_names = self.get_serialized_builder_names(names)
        self.limb.set_attribute(LimbAttribute.RIG_BUILDER_NAMES,
                                serialized_builder_names)

    def set_post_rig_builder_names(self, names):
        serialized_builder_names = self.get_serialized_builder_names(names)
        self.limb.set_attribute(LimbAttribute.POST_RIG_BUILDER_NAMES,
                                serialized_builder_names)

    @unlock_model
    def delete_attr(self, attribute_name: str):
        """

        Args:
            attribute_name:

        Returns:

        """
        attr = self.get_full_attribute_name(attribute_name)
        delete_attr(attr)
