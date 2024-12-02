from typing import Union

import pymel.core as pm
from maya import cmds
from pymel.core import Attribute

from smks_core.logging import LOGGER
from smks_core.maya.nodes.attributes.attribute_types import MultiAttr
from smks_core.maya.nodes.attributes.custom_attribute import CustomAttribute
from smks_core.maya.nodes.attributes.get.pymel import (
    get_pymel_attribute_instance)
from smks_core.maya.nodes.attributes.tools import delete_attr
from smks_core.pymonk.exceptions import MissingLimbModelAttributeError
from smks_core.pymonk.limbs.base_limb_extension import BaseLimbExtension
from smks_core.pymonk.maya.attribute_registry import AttributeRegistry
from smks_core.pymonk.maya.limb_model_decorators import unlock_limb_model
from smks_core.maya.nodes.tools import add_model_attribute


class MayaLimbAttributeManager(BaseLimbExtension):
    def __init__(self, limb):
        super().__init__(limb)

    @property
    def side_attr(self) -> Attribute:
        return self.get(AttributeRegistry.SIDE)

    @property
    def radius_attr(self) -> Attribute:
        return self.get(AttributeRegistry.RADIUS)

    @property
    def add_fk_attr(self) -> Attribute:
        return self.get(AttributeRegistry.ADD_FK)

    @property
    def add_ik_attr(self) -> Attribute:
        return self.get(AttributeRegistry.ADD_IK)

    @property
    def fk_attr(self) -> Attribute:
        return self.get(AttributeRegistry.FK)

    @property
    def ik_attr(self) -> Attribute:
        return self.get(AttributeRegistry.IK)

    @property
    def ik_anim_attr(self) -> Attribute:
        input_connections = pm.listConnections(self.ik_attr, p=True, s=True,
                                               d=False)
        if not input_connections:
            return self.ik_attr

        assert len(input_connections) == 1, ('Expected only one connection, '
                                             'got {input_connections}.')
        leader_attr = pm.PyNode(input_connections[0])
        LOGGER.warning(f'self.ik_attr ({self.ik_attr}) has incoming '
                       f'connections. Returning leader_attr ({leader_attr}) '
                       f'instead.')
        return leader_attr

    def get(self, attribute_name: Union[str, CustomAttribute]) -> Attribute:
        """

        Args:
            attribute_name:

        Returns:
            a Maya Attribute of the MayaLimbModel model.
        """
        try:
            return get_pymel_attribute_instance(self.limb.model,
                                                attribute_name)
        except pm.MayaAttributeError as e:
            LOGGER.debug(str(e))
            raise MissingLimbModelAttributeError(str(e))

    @unlock_limb_model
    def add(self, model_attribute: CustomAttribute) -> Attribute:
        """
        Add a new attribute to the MayaLimbModel model and set its default
        value.
        Args:
            model_attribute: ModelAttribute

        Returns:
            Newly created Maya Pymel Attribute instance.
        """
        limb_settings = self.limb.settings
        try:
            dv = getattr(limb_settings, model_attribute)
            if dv is not None:
                model_attribute.dv = dv
        except AttributeError as e:
            LOGGER.debug(str(e))
        new_attr = add_model_attribute(f'{self.limb.model}', model_attribute)
        new_attr_dv = pm.addAttr(new_attr, q=True, dv=True)
        return new_attr

    def get_full_attribute_name(self, attribute_name) -> str:
        if '.' in attribute_name:
            raise ValueError(f'Expected an attribute_name without any ".", '
                             f'got: {attribute_name}.')
        return f'{self.limb.model}.{attribute_name}'

    @unlock_limb_model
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
        self.add(MultiAttr(attribute_name, keyable=False))
