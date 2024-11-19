import json
from typing import Any

import pymel.core as pm
from maya import cmds
from pymel.core import Attribute, PyNode

from smks_core.logging import LOGGER

from smks_core.pymonk.assets.maya.builders.tools import delete_attr
from smks_core.pymonk.assets.maya.limbs.models.tools import add_model_attribute

from smks_core.pymonk.enums.pymonk_enum import PymonkEnum
from smks_core.pymonk.exceptions import MissingLimbModelAttributeError

from smks_core.maya.attributes.custom_attribute import (
    CustomAttribute)
from smks_core.maya.attributes.attribute_types import (
    MultiAttr)
from smks_core.pymonk.assets.maya.limbs._maya_limb_hierarchy_manager import (
    _MayaLimbHierarchyManager)
from smks_core.pymonk.assets.maya.limbs.models.attribute_registry import (
    AttributeRegistry as Ae)
from smks_core.pymonk.assets.maya.limbs.models.limb_model_decorators import (
    unlock_model)


class _MayaLimbAttributeManager(_MayaLimbHierarchyManager):
    """
    Class that controls a Maya PymelLimb's hierarchy (considered a models)
    """
    @staticmethod
    def _add_model_attribute(item: PyNode,
                             model_attribute: CustomAttribute) -> Attribute:
        """
        Add a new attribute to item and set its default value.
        Args:
            item:
            model_attribute:

        Returns:
            newly created Pymel attribute.
        """
        return add_model_attribute(f'{item}', model_attribute)

    @unlock_model
    def add_limb_attribute(self,
                           model_attribute: CustomAttribute) -> Attribute:
        """
        Add a new attribute to the MayaLimbModel model and set its default
        value.
        Args:
            model_attribute: ModelAttribute

        Returns:
            Newly created Maya Pymel Attribute instance.
        """
        # self._init_limb_settings()
        limb_settings = self.limb_settings
        try:
            dv = getattr(limb_settings, model_attribute)
            if dv is not None:
                model_attribute.dv = dv
        except AttributeError as e:
            LOGGER.debug(str(e))
        new_attr = self._add_model_attribute(self.model, model_attribute)
        new_attr_dv = pm.addAttr(new_attr, q=True, dv=True)
        return new_attr

    def add_attribute(self, attribute_model: CustomAttribute) -> Attribute:
        """
        Add a new attribute to the MayaLimbModel. New attribute's type
        depends on given attribute_model's properties.
        Args:
            attribute_model:

        Returns:
            pymel instance of an attribute
        """
        self.add_limb_attribute(attribute_model)
        return self.get_attribute(attribute_model)

    def __init__(self):
        super().__init__()
        self._limb_settings = None

    def get_attribute(self, attribute_name: str) -> Attribute:
        """

        Args:
            attribute_name:

        Returns:
            a Maya Attribute of the MayaLimbModel model.
        """
        try:
            return self.get_any_attribute(self.model, attribute_name)
        except pm.MayaAttributeError as e:
            LOGGER.debug(str(e))
            raise MissingLimbModelAttributeError(str(e))

    def get_full_attribute_name(self, attribute_name) -> str:
        if '.' in attribute_name:
            raise ValueError(f'Expected an attribute_name without any ".", '
                             f'got: {attribute_name}.')
        return f'{self.model.name()}.{attribute_name}'

    def set_side(self, side, lock=False):
        if side.lower() == 'explicit_center':
            side = PymonkEnum.CENTER
        self.model.side.set(lock=False)
        self.model.side.set(str(side).capitalize(), lock=lock)

    def set_type(self, limb_type: str, lock=False):
        self.model.otherType.set(lock=False)
        self.model.otherType.set(limb_type, lock=lock)

    @unlock_model
    def set_attribute(self, attr_name: str, value: Any):
        """
        Set self.pymel_limbs's attribute with given attr_name to given value.
        Args:
            attr_name: name of a PymelLimb attribute
            value: new value of the attribute
        """
        # Setting side differently than the rest
        if attr_name == Ae.SIDE:
            assert isinstance(value, str)
            value = value.capitalize()
            self.set_side(value, lock=True)
        elif attr_name == Ae.TYPE:
            assert isinstance(value, str)
            self.set_type(value, lock=True)
        else:
            attr = self.get_attribute(attr_name)
            connections = pm.listConnections(attr, d=False, s=True, p=True)
            if not connections:
                attr.set(lock=False)
                attr.set(value, lock=True)

    def set_radius(self, radius: float):
        self.set_attribute('radius', radius)

    def set_graph_position(self, graph_position):
        self.set_attribute(Ae.GRAPH_POSITION, graph_position)

    @staticmethod
    def get_serialized_builder_names(conditional_builder_tuples):
        serialized_builder_names = json.dumps(conditional_builder_tuples)
        return serialized_builder_names


    def set_guide_builder_names(self, names):
        serialized_builder_names = self.get_serialized_builder_names(names)
        self.set_attribute(Ae.GUIDE_BUILDER_NAMES, serialized_builder_names)

    def set_mod_builder_names(self, names):
        serialized_builder_names = self.get_serialized_builder_names(names)
        self.set_attribute(Ae.MOD_BUILDER_NAMES, serialized_builder_names)

    def set_rig_builder_names(self, names):
        serialized_builder_names = self.get_serialized_builder_names(names)
        self.set_attribute(Ae.RIG_BUILDER_NAMES, serialized_builder_names)

    def set_post_rig_builder_names(self, names):
        serialized_builder_names = self.get_serialized_builder_names(names)
        self.set_attribute(Ae.POST_RIG_BUILDER_NAMES, serialized_builder_names)

    @staticmethod
    def get_any_attribute(node, attribute_name: str) -> Attribute:
        """

        Args:
            node: maya node
            attribute_name: attribute name

        Returns:
            pm.Attribute instance.

        """
        return pm.PyNode(f'{node}.{attribute_name}')

    def get_attribute_value(self, attribute_model):
        model = self.model
        # assert [[None, 'HeadGuideBuilder']]
        if attribute_model == Ae.SIDE:
            LOGGER.info(f'returning self.side: {self.side}')
            return self.side
        elif attribute_model == Ae.TYPE:
            LOGGER.info(f'returning self.type: {self.type}')
            return self.type
        else:
            attribute = self.get_attribute(attribute_model)
            output = attribute.get()
            # Filter Vector class returned by Pymel on get float3 attributes
            return output.get() if isinstance(output, pm.dt.Vector) else output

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
