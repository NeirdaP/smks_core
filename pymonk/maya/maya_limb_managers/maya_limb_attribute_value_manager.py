from typing import Any, Tuple

import pymel.core as pm
from maya import cmds

from smks_core.maya.nodes.attributes.custom_attribute import CustomAttribute
from smks_core.maya.nodes.attributes.set.cmds import (
    get_set_attribute_kwargs_from_value_type)
from smks_core.pymonk.enums.pymonk_enum import PymonkEnum
from smks_core.pymonk.exceptions import MissingLimbModelAttributeError
from smks_core.pymonk.maya.limb_attributes import LimbAttribute
from smks_core.pymonk.maya.maya_limb_models.limb_model_decorators import (
    unlock_limb_model)
from smks_core.pymonk.maya.maya_limb_models.maya_limb_model import (
    MayaLimbModel)
from smks_core.pymonk.maya.maya_limb_models.maya_limb_model_tools import (
    get_default_local_position)
from smks_core.maya.nodes.attributes.get.cmds import get_node_attribute_value
from smks_core.python.object_types import check_type
from smks_core.pymonk.maya.maya_limb_managers.maya_limb_attribute_manager\
    import MayaLimbAttributeManager


class MayaLimbAttributeValueManager(MayaLimbAttributeManager):
    def __init__(self, limb):
        super().__init__(limb)

    def set_side(self, side, lock=False):
        if side.lower() == 'explicit_center':
            side = PymonkEnum.CENTER
        self.limb.model.side.set(lock=False)
        self.limb.model.side.set(str(side).capitalize(), lock=lock)

    def set_type(self, limb_type: str, lock=False):
        self.limb.model.otherType.set(lock=False)
        self.limb.model.otherType.set(limb_type, lock=lock)

    def get_value(self, attribute_model):
        """

        Args:
            attribute_model:

        Returns:

        """
        check_type(self.limb.model, MayaLimbModel)
        try:
            # node_attribute_name = f'{self.limb.model}.{attribute_model}'
            # value = cmds.getAttr(node_attribute_name)
            # return filter_fake_list_value(value)
            return get_node_attribute_value(self.limb.model, attribute_model)
        except ValueError as e:
            raise MissingLimbModelAttributeError(str(e))

    def get_value_or_default(self, attribute_model: CustomAttribute) -> Any:
        """
        Get the attribute's value from the MayaLimbModel, unless the attribute
        is missing, in which case the default value from LimbSettings will
        be returned.
        Args:
            attribute_model: attribute models instance.

        Returns:
            value.
        """
        check_type(self.limb.model, MayaLimbModel)
        if attribute_model == LimbAttribute.SIDE:
            return self.limb.side
        try:
            value = self.get_value(attribute_model)
        except MissingLimbModelAttributeError:
            self.add(attribute_model)
            value = self.get_value(attribute_model)
        return value

    @unlock_limb_model
    def set(self, attr_name: str, value: Any):
        """
        Set self.pymel_limbs's attribute with given attr_name to given value.
        Args:
            attr_name: name of a PymelLimb attribute
            value: new value of the attribute
        """
        # Setting side differently than the rest
        if attr_name == LimbAttribute.SIDE:
            check_type(value, str, 'value')
            value = value.capitalize()
            self.set_side(value, lock=True)
        else:
            attr = self.get(attr_name)

            # IMPORTANT - Set only non-connected attributes
            connections = pm.listConnections(attr, d=False, s=True, p=True)
            if not connections:
                attr.set(lock=False)
                kwargs = get_set_attribute_kwargs_from_value_type(value)
                attr.set(value, lock=True, **kwargs)

    def set_model_position(self, position: Tuple[float, float, float]=None):
        check_type(self.limb.model, MayaLimbModel)
        default_position = get_default_local_position(
                self.limb.model, self.limb.default_settings)
        local_position = position if position else default_position
        self.limb.model.t.set(*local_position)
