import json

from maya import cmds
from pymel.core import Attribute

from smks_core.maya.nodes.attributes.attribute_types import MultiAttr
from smks_core.maya.nodes.attributes.custom_attribute import CustomAttribute
from smks_core.maya.nodes.attributes.tools import delete_attr

from smks_core.pymonk.exceptions import MissingLimbModelAttributeError
from smks_core.pymonk.limbs.base_limb_extension import BaseLimbExtension

from smks_core.pymonk.maya.attribute_registry import AttributeRegistry
from smks_core.pymonk.maya.limb_model_decorators import unlock_model


class _MayaLimbAttributeManager(BaseLimbExtension):
    """
    Class that controls a Maya PymelLimb's hierarchy (considered a models)
    """
    def add_attribute(self, attribute_model: CustomAttribute) -> Attribute:
        """
        Add a new attribute to the MayaLimbModel. New attribute's type
        depends on given attribute_model's properties.
        Args:
            attribute_model:

        Returns:
            pymel instance of an attribute
        """
        self.limb.add_limb_attribute(attribute_model)
        return self.limb.get_attribute(attribute_model)

    def __init__(self, limb):
        super().__init__(limb)
        self._limb_settings = None

    def get_full_attribute_name(self, attribute_name) -> str:
        if '.' in attribute_name:
            raise ValueError(f'Expected an attribute_name without any ".", '
                             f'got: {attribute_name}.')
        return f'{self.limb.model.name()}.{attribute_name}'

    def set_radius(self, radius: float):
        self.limb.set_attribute('radius', radius)

    def set_graph_position(self, graph_position):
        self.limb.set_attribute(AttributeRegistry.GRAPH_POSITION,
                                graph_position)

    @staticmethod
    def get_serialized_builder_names(conditional_builder_tuples):
        serialized_builder_names = json.dumps(conditional_builder_tuples)
        return serialized_builder_names

    def set_guide_builder_names(self, names):
        serialized_builder_names = self.get_serialized_builder_names(names)
        self.limb.set_attribute(AttributeRegistry.GUIDE_BUILDER_NAMES,
                                serialized_builder_names)

    def set_mod_builder_names(self, names):
        serialized_builder_names = self.get_serialized_builder_names(names)
        self.limb.set_attribute(AttributeRegistry.MOD_BUILDER_NAMES,
                                serialized_builder_names)

    def set_rig_builder_names(self, names):
        serialized_builder_names = self.get_serialized_builder_names(names)
        self.limb.set_attribute(AttributeRegistry.RIG_BUILDER_NAMES,
                                serialized_builder_names)

    def set_post_rig_builder_names(self, names):
        serialized_builder_names = self.get_serialized_builder_names(names)
        self.limb.set_attribute(AttributeRegistry.POST_RIG_BUILDER_NAMES,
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

    @unlock_model
    def reset_multi_attr(self, attribute_name: str):
        """
        reset an attribute from a limbs loc. Deletes all the connections and
        reset the list
        Args:
            attribute_name: name of the attribute to reset

        Returns:

        Raises:
            MissingPymelLimbAttributeError: if attribute doest nos exist.
            PymelLimbMultiAttributeError: if attribute is not a multi attr.

        """
        attr = self.get_full_attribute_name(attribute_name)
        if not cmds.objExists(attr):
            raise MissingLimbModelAttributeError(f'attr: {attr} does not '
                                                 f'exist.')
        delete_attr(attr)
        self.add_attribute(MultiAttr(attribute_name, keyable=False))
