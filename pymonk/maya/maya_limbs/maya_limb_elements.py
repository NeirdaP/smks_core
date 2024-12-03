from collections import OrderedDict
from typing import Optional, Tuple, List

from maya import cmds
from pymel.core.nodetypes import Transform, Joint

from smks_core.logging import LOGGER
from smks_core.maya.naming_conventions.enums import RiggingNodeType
from smks_core.maya.naming_conventions.naming_convention import (
    NamingConvention)
from smks_core.maya.naming_conventions.tools import get_convention
from smks_core.pymonk.exceptions import (LimbModelMultiAttributeError,
                                         BaseGuideError,
                                         MissingLimbModelAttributeError)
from smks_core.pymonk.maya.attribute_registry import AttributeRegistry
from smks_core.pymonk.maya.maya_limb_models.limb_model_decorators import (
    unlock_model)
from smks_core.pymonk.maya.maya_limb_models.maya_limb_model import (
    MayaLimbModel)
from smks_core.pymonk.maya.maya_limbs.maya_limb_boolean_states import \
    MayaLimbBooleanStates
from smks_core.python.object_types import check_type


class MayaLimbElements(MayaLimbBooleanStates):
    @property
    def model(self):
        return self._model

    @model.setter
    def model(self, model: MayaLimbModel):
        self._model = model
        self._init_from_model()

    @property
    def namespace(self):
        return self.model.namespace()

    @property
    def unique_label(self) -> Optional[str]:
        """
        Returns: <limb_label><increment>
        """
        if self.model is None:
            return None
        core_name = self.limb_label
        check_type(core_name, str, 'core_name')
        increment = self.increment
        increment = str(increment) if increment else ''
        return f'{core_name}{increment}'

    @property
    def sided_unique_label(self) -> str:
        """
        Returns: <side>_<unique_label>
        """
        return f'{self.side}_{self.unique_label}'

    @property
    def naming_convention(self) -> NamingConvention:
        return get_convention(self.naming_convention_name)

    @unlock_model
    def update_model_name(self) -> Optional[Tuple[str, MayaLimbModel]]:
        """
        Compute name based on increment attribute's value and sets self's
        name if any different.
        Returns:
            New name if renamed, else None
        """
        new_name = self.naming_convention.get_name(core_name=self.unique_label,
                item_type=RiggingNodeType.LIMB, side=self.side,
                extra_part='')
        old_name = self.model.nodeName()
        if old_name != new_name:
            result = self.model.rename(new_name)
            return old_name, result
        return None

    @property
    def follower_models(self) -> list:
        try:
            return  self.elements.get_list(AttributeRegistry.FOLLOWERS)
        except LimbModelMultiAttributeError:
            return []

    @property
    def follower_names(self) -> List[str]:
        attr_name = f'{self.model}.{AttributeRegistry.FOLLOWERS}'
        if not cmds.objExists(attr_name):
            return []
        return cmds.listConnections(attr_name, d=True, s=False)

    @property
    def leader_model(self) -> MayaLimbModel:
        return self.elements.get_single(AttributeRegistry.LEADER)

    @property
    def options_table(self) -> OrderedDict:
        return OrderedDict([(AttributeRegistry.FK, self.add_fk),
                            (AttributeRegistry.IK, self.add_ik),
                            (AttributeRegistry.RIBBON, self.add_ribbon), (
                            AttributeRegistry.IK_SPLINE,
                            self.add_ik_spline)])

    @property
    def options(self) -> object:
        return self.options_table.values()

    @property
    def true_options(self) -> dict:
        """
        Returns: dict with only the limb options that are set to True.
        """
        true_options = {key: value for key, value in self.options_table.items()
                        if value is True}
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
    def base_guide(self) -> Transform:
        try:
            base_guide = self.elements.get_single(AttributeRegistry.BASE_GUIDE)
            if not base_guide:
                raise BaseGuideError(f'Limb {self} does not have any base '
                                     f'guide.')
            return base_guide
        except MissingLimbModelAttributeError as e:
            LOGGER.warning(str(e))
            raise BaseGuideError(str(e))

    @property
    def up_guide(self) -> Transform:
        return self.elements.get_single(AttributeRegistry.UP_GUIDE)

    @up_guide.setter
    def up_guide(self, guide: Transform):
        self.connections.connect_multi_element(guide,
                                               AttributeRegistry.UP_GUIDE)

    @property
    def tip_guide(self) -> Transform:
        return self.elements.get_single(AttributeRegistry.TIP_GUIDE)

    @property
    def guides(self) -> List[Transform]:
        return self.elements.get_list(AttributeRegistry.GUIDES)

    @property
    def split_guides(self) -> List[Transform]:
        base_guide = self.base_guide
        tip_guide = self.tip_guide
        up_guide = self.up_guide
        LOGGER.info(f'base_guide: {base_guide}')
        LOGGER.info(f'tip_guide: {tip_guide}')
        LOGGER.info(f'up_guide: {up_guide}')

        guides = self.guides
        LOGGER.info(f'guides: {guides}')
        core_guides = (base_guide, tip_guide, up_guide)
        LOGGER.info(f'core_guides: {core_guides}')
        split_guides = [guide for guide in guides if guide not in core_guides]
        LOGGER.info(f'split_guides: {split_guides}')
        return split_guides

    @property
    def guide_joints(self) -> List[Joint]:
        return self.elements.get_list(AttributeRegistry.GUIDE_JOINTS)

    @property
    def base_guide_joint(self) -> Joint:
        return self.guide_joints[0]

    @property
    def last_guide_joint(self) -> Joint:
        return self.guide_joints[-1]

    @property
    def split_guide_joints(self) -> List[Joint]:
        # return [guide_joint for guide_joint in self.guide_joints
        #         if guide_joint not in (self.base_guide_joint,)]

        base_guide_joint = self.base_guide_joint
        LOGGER.info(f'base_guide_joint: {base_guide_joint}')

        guide_joints = self.guide_joints
        LOGGER.info(f'guide_joints: {guide_joints}')

        core_guide_joints = (base_guide_joint,)
        LOGGER.info(f'core_guide_joints: {core_guide_joints}')

        split_guide_joints = [guide_joint for guide_joint in guide_joints if
                              guide_joint not in core_guide_joints]
        LOGGER.info(f'split_guide_joints: {split_guide_joints}')

        return split_guide_joints

    @property
    def guides_memory(self):
        return self.elements.get_list(AttributeRegistry.GUIDES_MEMORY)

    #  __     __
    # |__) | / _`
    # |  \ | \__>
    @property
    def tip_joint(self) -> Joint:
        return self.elements.get_single(AttributeRegistry.TIP_JOINT)

    @property
    def fk_anims(self) -> List[Transform]:
        return self.elements.get_list(AttributeRegistry.FK_ANIMS)

    @property
    def ik_anims(self) -> List[Transform]:
        return self.elements.get_list(AttributeRegistry.IK_ANIMS)

    @property
    def bend_anims(self) -> List[Transform]:
        return self.elements.get_list(AttributeRegistry.BEND_ANIMS)

    @property
    def bend_extreme_anims(self) -> List[Transform]:
        return self.elements.get_list(AttributeRegistry.BEND_EXTREME_ANIMS)

    @property
    def micro_anims(self) -> List[Transform]:
        return self.elements.get_list(AttributeRegistry.MICRO_ANIMS)

    @property
    def anims(self) -> List[Transform]:
        anims = []
        for anim_group in (
        self.fk_anims, self.ik_anims, self.bend_anims, self.bend_extreme_anims,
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
        return self.elements.get_list(AttributeRegistry.IK_JOINTS)

    @property
    def ik_base_anim(self):
        return self.elements.get_single(AttributeRegistry.IK_BASE_ANIM)

    @property
    def ik_base_snap(self):
        return self.elements.get_single(AttributeRegistry.IK_BASE_SNAP)

    @property
    def fk_pv(self):
        return self.elements.get_single(AttributeRegistry.FK_PV)

    @property
    def ik_pv(self):
        return self.elements.get_single(AttributeRegistry.IK_PV_ANIM)

    @property
    def ik_handles(self):
        return self.elements.get_list(AttributeRegistry.IK_HANDLES)

    @property
    def ik_handle(self):
        return self.elements.get_list(AttributeRegistry.IK_HANDLES)[0]

    @property
    def switch_anim(self):
        if self._switch_anim is None:
            self._switch_anim = self.get_switch_anim_recursive()
        _switch_anim = self._switch_anim
        if _switch_anim:
            return _switch_anim
        return self.elements.get_single(AttributeRegistry.SWITCH_ANIM)

    @property
    def skin_joints(self) -> List[Joint]:
        return self.elements.get_list(AttributeRegistry.SKIN_JOINTS)

    @property
    def base_skin_joint(self) -> Joint:
        return self.skin_joints[0]

    @property
    def fk_joints(self) -> List[Joint]:
        return self.elements.get_list(AttributeRegistry.FK_JOINTS)
