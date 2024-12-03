from collections import OrderedDict
from typing import Optional, List

import pymel.core as pm
from maya import cmds
from pymel.core import PyNode
from pymel.core.nodetypes import Transform, Joint

from smks_core.logging import LOGGER

from smks_core.pymonk.limbs.base_limb_extension import BaseLimbExtension
from smks_core.pymonk.limbs.limb import Limb
from smks_core.pymonk.maya.maya_limb_models.limb_model_decorators import unlock_limb_model

from smks_core.pymonk.maya.maya_limb_models.maya_limb_model import MayaLimbModel
from smks_core.pymonk.maya.attribute_registry import AttributeRegistry

from smks_core.pymonk.exceptions import (LimbModelMultiAttributeError,
                                         MissingLimbModelAttributeError,
                                         BaseGuideError, FollowerError,
                                         FollowerCycleError)


class MayaLimbElementsManager(BaseLimbExtension):
    """
    Class that controls a Maya PymelLimb (considered a models)
    """

    def __init__(self, limb: Limb):
        super().__init__(limb)

    def get_list(self, attribute_name) -> list:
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
        connections = self.get_list(attribute_name)
        if not connections:
            return None
        if len(connections) > 1:
            raise LimbModelMultiAttributeError(f'Expected a single connection '
                                               f'in attribute named '
                                               f'\'{attribute_name}\', got '
                                               f'{len(connections)}.')
        return connections[0]

    #
    #  /\  |\ | |  |\/|
    # /~~\ | \| |  |  |
    #
    def get_guides_for_placement(self) -> List[Transform]:
        """
        Returns:
            Guides in a specific order for placement accuracy (base needs to
            be placed first, then tip, then up, so that split guide can
            finally be placed on the proper plane).
        """
        return [self.base_guide, self.tip_guide,
                self.up_guide] + self.split_guides
