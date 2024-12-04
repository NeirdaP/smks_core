from typing import Optional, List

import pymel.core as pm
from maya import cmds
from pymel.core import PyNode

from smks_core.maya.nodes.attributes.custom_attribute import CustomAttribute
from smks_core.pymonk.limbs.base_limb_extension import BaseLimbExtension
from smks_core.pymonk.limbs.limb import Limb

from smks_core.pymonk.exceptions import (LimbModelMultiAttributeError,
                                         MissingLimbModelAttributeError)
from smks_core.pymonk.maya.attribute_registry import AttributeRegistry
from smks_core.pymonk.maya.maya_limb_managers.maya_limb_connection_manager\
    import MayaLimbConnectionManager


class MayaLimbElementsManager(BaseLimbExtension):
    """
    Class that controls a Maya PymelLimb (considered a models)
    """

    def __init__(self, limb: Limb):
        super().__init__(limb)
        self._connect = None

    @property
    def connect(self) -> MayaLimbConnectionManager:
        if self._connect is None:
            self._connect = MayaLimbConnectionManager(self.limb)
        return self._connect

    def add_multi(self, element: PyNode, attribute_model: CustomAttribute,
            plug_name: CustomAttribute=AttributeRegistry.LIMB_PART_TYPE):
        self.connect.multi(element, attribute_model,
                                   plug_name=plug_name)

    def get_multi(self, attribute_name) -> List[PyNode]:
        """
        Args:
            attribute_name: attribute name to search connections from

        Returns:
            all connections from given attribute or None

        Raises:
            PymelLimbAttributeError: if self has no attribute named like
            attribute_name's value.
            PymelLimbMultiAttributeError: if no connection is found from given
            attribute.
        """
        try:
            attribute = self.limb.attribute.get(attribute_name)
        except MissingLimbModelAttributeError:
            return []
        try:
            connections = pm.listConnections(attribute, d=True, s=False)
            return connections
        except pm.MayaAttributeError:
            return []

    def get_multi_names(self, attribute_name) -> List[str]:
        """
        Args:
            attribute_name: attribute name to search connections from

        Returns:
            all connections from given attribute or None

        Raises:
            PymelLimbAttributeError: if self has no attribute named like
            attribute_name's value.
            PymelLimbMultiAttributeError: if no connection is found from given
            attribute.
        """
        attr_name = f'{self.limb.model}.{attribute_name}'
        if not cmds.objExists(attr_name):
            return []
        return cmds.listConnections(attr_name, d=True, s=False) or []

    def get_single(self, attribute_name: str) -> Optional[PyNode]:
        """

        Args:
            attribute_name: attribute name to search a connection from.

        Returns:
            first and unique connection found from given attribute.

        Raises:
            LimbModelMultiAttributeError: if given attribute has more than
            one node connected.
        """
        connections = self.get_multi(attribute_name)
        if not connections:
            return None
        if len(connections) > 1:
            raise LimbModelMultiAttributeError(f'Expected a single connection '
                                               f'in attribute named '
                                               f'\'{attribute_name}\', got '
                                               f'{len(connections)}.')
        return connections[0]
