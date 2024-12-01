from collections import OrderedDict
from typing import Optional, List

import pymel.core as pm
from maya import cmds
from pymel.core import PyNode
from pymel.core.nodetypes import Transform

from smks_core.logging import LOGGER

from smks_core.pymonk.limbs.base_limb_extension import BaseLimbExtension
from smks_core.pymonk.limbs.limb import Limb

from smks_core.pymonk.maya.maya_limb_connection_manager import (
    MayaLimbConnectionManager)
from smks_core.pymonk.maya.maya_limb_model import MayaLimbModel
from smks_core.pymonk.maya.attribute_registry import AttributeRegistry

from smks_core.pymonk.limbs.settings.limb_settings import LimbSettings
from smks_core.pymonk.limbs.settings.tools import get_limb_settings
from smks_core.pymonk.exceptions import (LimbModelMultiAttributeError,
                                         MissingLimbModelAttributeError,
                                         BaseGuideError)


class MayaLimbElementsManager(BaseLimbExtension):
    """
    Class that controls a Maya PymelLimb (considered a models)
    """

    def _init_limb_settings(self):
        """
        Returns: LimbSettings instance
        """
        return get_limb_settings(self.limb.build_type, self.limb.type)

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
            attribute = self.limb.get_attribute(attribute_name)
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
            return  self.limb.get_elements(AttributeRegistry.FOLLOWERS)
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
        return self.limb.elements.get_single(AttributeRegistry.LEADER)

    @property
    def options_table(self) -> OrderedDict:
        return OrderedDict([(AttributeRegistry.FK, self.add_fk),
                            (AttributeRegistry.IK, self.add_ik),
                            (AttributeRegistry.RIBBON, self.add_ribbon),
                            (AttributeRegistry.IK_SPLINE, self.add_ik_spline)])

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
                    sub_parts[AttributeRegistry.BEND_EXTREME] = self.bend_extreme_anims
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
        return self.root.get_element(AttributeRegistry.GUIDES_GRP)

    @property
    def base_guide(self) -> Transform:
        try:
            base_guide = self.limb.get_element(AttributeRegistry.BASE_GUIDE)
            if not base_guide:
                raise BaseGuideError(f'Limb {self} does not have any base '
                                     f'guide.')
            return base_guide
        except MissingLimbModelAttributeError as e:
            LOGGER.warning(str(e))
            raise BaseGuideError(str(e))

    @property
    def up_guide(self) -> Transform:
        return self.limb.get_element(AttributeRegistry.UP_GUIDE)

    @property
    def tip_guide(self) -> Transform:
        return self.limb.get_element(AttributeRegistry.TIP_GUIDE)

    @property
    def guides(self) -> List[Transform]:
        return self.limb.get_elements(AttributeRegistry.GUIDES)

    @property
    def guide_joints(self) -> list:
        return self.limb.element.get_list(AttributeRegistry.GUIDE_JOINTS)



    @property
    def split_guides(self) -> list:
        base_guide = self.base_guide
        tip_guide = self.tip_guide
        up_guide = self.up_guide
        return [guide for guide in self.guides
                if guide not in (base_guide, tip_guide, up_guide)]

    #  __     __
    # |__) | / _`
    # |  \ | \__>
    @property
    def tip_joint(self) -> Transform:
        return self.limb.get_element(AttributeRegistry.TIP_JOINT)

    @property
    def fk_anims(self) -> list:
        return self.limb.get_elements(AttributeRegistry.FK_ANIMS)

    @property
    def ik_anims(self) -> list:
        return self.limb.get_elements(AttributeRegistry.IK_ANIMS)

    @property
    def bend_anims(self) -> list:
        return self.limb.get_elements(AttributeRegistry.BEND_ANIMS)

    @property
    def bend_extreme_anims(self) -> list:
        return self.limb.get_elements(AttributeRegistry.BEND_EXTREME_ANIMS)

    @property
    def micro_anims(self) -> list:
        return self.limb.get_elements(AttributeRegistry.MICRO_ANIMS)

    @property
    def anims(self) -> list:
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
    def leader_anims(self) -> list:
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
    def ik_joints(self):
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

    @property
    def limb_settings(self):
        if not self._limb_settings:
            self._limb_settings = self._init_limb_settings()
            self.update_from_current_settings(self._limb_settings)
        return self._limb_settings

    @limb_settings.setter
    def limb_settings(self, limb_settings):
        if not isinstance(limb_settings, LimbSettings):
            raise TypeError(f'Expected settings of type LimbSettings, got: '
                            f'{limb_settings} of type {type(limb_settings)}.')
        self._limb_settings = limb_settings

    def get_children(self, recursive=False) -> tuple:
        children = self.limb.children
        if not recursive:
            return children
        if children:
            for child in children:
                children += child.get_children(recursive=recursive)
        return children

    def get_axis_units(self, absolute_graph_direction):
        """
        :param absolute_graph_direction: 1 for graph direction, 0 if not.
        :type absolute_graph_direction: int
        :return: amount of units based on limb settings such as amount of anim
        controllers, guides, or segments.
        :rtype: int
        """
        assert absolute_graph_direction in (0, 1), (
            f'Expected either 0 or 1 as graph_direction, got: '
            f'{absolute_graph_direction}.')
        if absolute_graph_direction:
            if self.anims:
                anims_amount = max(len(self.fk_anims),
                                   len(self.ik_anims),
                                   len(self.bend_anims),
                                   len(self.bend_extreme_anims),
                                   len(self.micro_anims))
                return anims_amount

            # if self.guides:
            #     guides_amount = len(self.guides)
            #     return guides_amount
            return self.segments
        else:
            options_sum = max(len(self.sub_parts), 1)
            return options_sum

    def get_guide_axis_units(self, absolute_graph_direction):
        """
        :param absolute_graph_direction: 1 for graph direction, 0 if not.
        :type absolute_graph_direction: int
        :return: amount of units based on limb settings such as amount of anim
        controllers, guides, or segments.
        :rtype: int
        """
        assert absolute_graph_direction in (0, 1), (
            f'Expected either 0 or 1 as graph_direction, got: '
            f'{absolute_graph_direction}.')
        if absolute_graph_direction:
            if self.guides:
                guides_amount = max(len(self.guides),
                                   len(self.guide_joints))
                return guides_amount

            # if self.guides:
            #     guides_amount = len(self.guides)
            #     return guides_amount
            return self.segments
        else:
            options_sum = max(len(self.guide_sub_parts), 1)
            return options_sum


    #
    #  /\  |\ | |  |\/|
    # /~~\ | \| |  |  |
    #
    def update_from_current_settings(self, limb_settings: LimbSettings):
        """
        Update given limb_settings from self's settings.
        Args:
            limb_settings:
        """
        for attr in AttributeRegistry.USER_SETTINGS:
            value = self.limb.get_attribute_value(attr)
            setattr(limb_settings, attr, value)

    def get_guides_for_placement(self) -> list:
        """
        Returns:
            Guides in a specific order for placement accuracy (base needs to
            be placed first, then tip, then up, so that split guide can
            finally be placed on the proper plane).
        """
        return [self.base_guide, self.tip_guide,
                self.up_guide] + self.split_guides
