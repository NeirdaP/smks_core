from collections import OrderedDict
from typing import Optional, List

import pymel.core as pm
from maya import cmds
from pymel.core import PyNode
from pymel.core.nodetypes import Transform, Joint

from smks_core.logging import LOGGER

from smks_core.pymonk.limbs.base_limb_extension import BaseLimbExtension
from smks_core.pymonk.limbs.limb import Limb
from smks_core.pymonk.maya.limb_model_decorators import unlock_limb_model

from smks_core.pymonk.maya.maya_limb_connection_manager import (
    MayaLimbConnectionManager)
from smks_core.pymonk.maya.maya_limb_model import MayaLimbModel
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
        self._connections = None

    @property
    def connections(self):
        if self._connections is None:
            self._connections = MayaLimbConnectionManager(self.limb)
        return self._connections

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

    @property
    def protected_groups(self):
        return self.get_list(AttributeRegistry.PROTECTED_ELEMENTS)

    @property
    def follower_models(self) -> list:
        try:
            return  self.get_list(AttributeRegistry.FOLLOWERS)
        except LimbModelMultiAttributeError:
            return []

    @property
    def follower_names(self) -> List[str]:
        attr_name = f'{self.limb.model}.{AttributeRegistry.FOLLOWERS}'
        if not cmds.objExists(attr_name):
            return []
        return cmds.listConnections(attr_name, d=True, s=False)

    @property
    def leader_model(self) -> MayaLimbModel:
        return self.get_single(AttributeRegistry.LEADER)

    @property
    def options_table(self) -> OrderedDict:
        return OrderedDict([(AttributeRegistry.FK, self.limb.add_fk),
                            (AttributeRegistry.IK, self.limb.add_ik),
                            (AttributeRegistry.RIBBON, self.limb.add_ribbon),
                            (AttributeRegistry.IK_SPLINE,
                             self.limb.add_ik_spline)])

    @property
    def options(self) -> object:
        return self.options_table.values()

    @property
    def true_options(self) -> dict:
        """
        Returns: dict with only the limb options that are set to True.
        """
        true_options = {key: value for key, value
                        in self.options_table.items() if value is True}
        return true_options

    @property
    def sub_parts(self) -> OrderedDict:
        """
        Return the actual sub parts that emanates from the true_options.
        For instance when Ribbon is True, then both leader and follower
        controllers are to be created which represents two separated types of
        sub parts.
        :return: dict of sub parts, based on true_options.
        :rtype: OrderedDict
        """
        sub_parts = OrderedDict()
        true_options = self.true_options
        for key, value in true_options.items():
            if key in (AttributeRegistry.RIBBON, AttributeRegistry.IK_SPLINE):
                if value:
                    sub_parts[AttributeRegistry.BEND] = self.bend_anims
                    sub_parts[AttributeRegistry.BEND_EXTREME] = (
                        self.bend_extreme_anims)
                    sub_parts[AttributeRegistry.MICRO] = self.micro_anims
            elif key == AttributeRegistry.FK and value:
                sub_parts[key] = self.fk_anims
            elif key == AttributeRegistry.IK and value:
                sub_parts[key] = self.ik_anims
        return sub_parts

    @property
    def guide_sub_parts(self) -> tuple:
        """
        Return the actual sub parts that emanates from the true_options.
        For instance when Ribbon is True, then both leader and follower
        controllers are to be created which represents two separated types of
        sub parts.
        :return: dict of sub parts, based on true_options.
        :rtype: OrderedDict
        """
        return 'guides', 'guide_jnts'

    #  __          __   ___  __
    # / _` |  | | |  \ |__  /__`
    # \__> \__/ | |__/ |___ .__/
    @property
    def guides_grp(self) -> Transform:
        return self.limb.root.elements.get_single(AttributeRegistry.GUIDES_GRP)

    @property
    def base_guide(self) -> Transform:
        try:
            base_guide = self.get_single(AttributeRegistry.BASE_GUIDE)
            if not base_guide:
                raise BaseGuideError(f'Limb {self} does not have any base '
                                     f'guide.')
            return base_guide
        except MissingLimbModelAttributeError as e:
            LOGGER.warning(str(e))
            raise BaseGuideError(str(e))

    @property
    def up_guide(self) -> Transform:
        return self.get_single(AttributeRegistry.UP_GUIDE)

    @property
    def tip_guide(self) -> Transform:
        return self.get_single(AttributeRegistry.TIP_GUIDE)

    @property
    def guides(self) -> List[Transform]:
        return self.get_list(AttributeRegistry.GUIDES)

    @property
    def guide_joints(self) -> List[Joint]:
        return self.get_list(AttributeRegistry.GUIDE_JOINTS)

    @property
    def base_guide_joint(self) -> Joint:
        return self.guide_joints[0]

    @property
    def last_guide_joint(self) -> Joint:
        return self.guide_joints[-1]

    @property
    def split_guides(self) -> List[Transform]:
        base_guide = self.base_guide
        tip_guide = self.tip_guide
        up_guide = self.up_guide
        return [guide for guide in self.guides
                if guide not in (base_guide, tip_guide, up_guide)]

    #  __     __
    # |__) | / _`
    # |  \ | \__>
    @property
    def tip_joint(self) -> Joint:
        return self.get_single(AttributeRegistry.TIP_JOINT)

    @property
    def fk_anims(self) -> List[Transform]:
        return self.get_list(AttributeRegistry.FK_ANIMS)

    @property
    def ik_anims(self) -> List[Transform]:
        return self.get_list(AttributeRegistry.IK_ANIMS)

    @property
    def bend_anims(self) -> List[Transform]:
        return self.get_list(AttributeRegistry.BEND_ANIMS)

    @property
    def bend_extreme_anims(self) -> List[Transform]:
        return self.get_list(AttributeRegistry.BEND_EXTREME_ANIMS)

    @property
    def micro_anims(self) -> List[Transform]:
        return self.get_list(AttributeRegistry.MICRO_ANIMS)

    @property
    def anims(self) -> List[Transform]:
        anims = []
        for anim_group in (self.fk_anims,
                           self.ik_anims,
                           self.bend_anims,
                           self.bend_extreme_anims,
                           self.micro_anims):
            if anim_group:
                anims += anim_group
        return anims

    @property
    def leader_anims(self) -> List[Transform]:
        # return self.get_elements(AttributeRegistry.LEADER_ANIMS)
        bend_extreme_anims = self.bend_extreme_anims
        bend_anims = self.bend_anims
        if not bend_extreme_anims and not bend_anims:
            return []
        leader_anims = list(bend_anims)
        extreme_amount = len(bend_extreme_anims)
        assert extreme_amount == 2, (
            f'Expected 2 extreme bend anims, got {extreme_amount}: '
            f'{bend_extreme_anims}.')
        leader_anims.insert(0, bend_extreme_anims[0])
        leader_anims.append(bend_extreme_anims[-1])
        return leader_anims

    @property
    def ik_joints(self) -> List[Joint]:
        return self.get_list(AttributeRegistry.IK_JOINTS)

    @property
    def ik_base_anim(self):
        return self.get_single(AttributeRegistry.IK_BASE_ANIM)

    @property
    def ik_base_snap(self):
        return self.get_single(AttributeRegistry.IK_BASE_SNAP)

    @property
    def fk_pv(self):
        return self.get_single(AttributeRegistry.FK_PV)

    @property
    def ik_pv(self):
        return self.get_single(AttributeRegistry.IK_PV_ANIM)

    def get_children(self, recursive=False) -> tuple:
        children = self.limb.children
        if not recursive:
            return children
        if children:
            for child in children:
                children += child.get_children(recursive=recursive)
        return children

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

    @unlock_limb_model
    def add_follower(self, follower):
        """
        Args:
            follower:

        Returns:

        Raises:
            TypeError: if given follower is not a PymelLimb.
            FollowerError: if self is already a follower or follower, or if
            follower is already a follower of self
        """
        if follower.model in self.limb.follower_models:
            raise FollowerError(f'Limb {follower} is already a follower of '
                                f'{self}.')
        elif self.limb.model in follower.follower_models:
            raise FollowerCycleError(f'Limb {self} is already a follower of '
                                     f'{follower}.')
        self.limb.connections.connect_multi_element(
                follower.model, AttributeRegistry.FOLLOWERS,
                plug_name=AttributeRegistry.FOLLOWER_PLUG)
