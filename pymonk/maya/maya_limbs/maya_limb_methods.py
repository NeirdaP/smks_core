from typing import Dict, Any, List, Optional, Tuple

import pymel.core as pm
from pymel.core.nodetypes import Transform

from smks_core.logging import LOGGER
from smks_core.maya.nodes.attributes.custom_attribute import CustomAttribute
from smks_core.maya.nodes.attributes.set.cmds import set_attribute_value
from smks_core.pymonk.enums.pymonk_enum import PymonkEnum
from smks_core.pymonk.exceptions import (MissingLimbModelAttributeError,
                                         NotDeletedError)
from smks_core.pymonk.limbs.settings.limb_settings import LimbSettings
from smks_core.pymonk.maya.attribute_registry import AttributeRegistry
from smks_core.pymonk.maya.builders.limb_initializers.limb_initializer import (
    LimbInitializer)
from smks_core.pymonk.maya.maya_limb_models.limb_model_decorators import (
    unlock_model)
from smks_core.pymonk.maya.maya_limb_models.maya_limb_model import \
    MayaLimbModel
from smks_core.pymonk.maya.maya_limbs.maya_limb_managers import (
    MayaLimbManagers)
from smks_core.pymonk.settings.graph_settings import get_units_from_pixels
from smks_core.python.object_types import check_type


class MayaLimbMethods(MayaLimbManagers):
    def initialize(self, limb_settings: LimbSettings):
        return LimbInitializer(self, limb_settings)


    def set_level_of_detail(self, level, recursive):
        """
        Set the level of detail for the display attributes of the current limb.

        Args:
            level: The level of detail.
            recursive (bool): recursion state

        Returns:
            None.

        Raises:
            ValueError: If the level is not between 1 and 3.
        """
        assert -1 < level < 3, f'Expected a level of 0, 1 or 2, got: {level}.'
        level_0_attributes = (None,)
        level_1_attributes = (AttributeRegistry.BEND_ANIMS_DISPLAY,)
        level_2_attributes = (AttributeRegistry.BEND_ANIMS_DISPLAY,
                              AttributeRegistry.MICRO_ANIMS_DISPLAY)
        visible_attributes = (level_0_attributes, level_1_attributes,
                              level_2_attributes)[level]
        for attribute_name in level_2_attributes:
            try:
                attribute = self.attribute.get(attribute_name)
                state = attribute_name in visible_attributes
                attribute.set(state)
            except MissingLimbModelAttributeError as e:
                pass

        if recursive:
            for child in self.hierarchy.children:
                child.set_level_of_detail(level, recursive=recursive)

    @unlock_model
    def set_model_attribute_value(self, attribute_name: str, value):
        set_attribute_value(f'{self.model}.{attribute_name}', value)

    def update_from_current_settings(self, limb_settings: LimbSettings):
        """
        Update given limb_settings from self's settings.
        Args:
            limb_settings:
        """
        for attr in AttributeRegistry.USER_SETTINGS:
            setattr(limb_settings, attr, self.attribute.get_value(attr))

    def apply_settings_dict(self, settings_dict: Dict[CustomAttribute, Any]):
        for attribute_name, value in settings_dict.items():
            try:
                self.attribute.set(attribute_name, value)
            except MissingLimbModelAttributeError as e:
                LOGGER.warning(str(e))

        # color is not stored and has to be updated from side value (if any).
        side = settings_dict.pop(AttributeRegistry.SIDE, None)
        if side:
            color = PymonkEnum.SIDE_TO_COLOR.get(side)
            self.attribute.set(AttributeRegistry.COLOR, color)

    def add_and_set(self, custom_attribute: CustomAttribute):
        """
        Set model attribute corresponding to custom_attribute, or add it
        first if necessary.
        Args:
            custom_attribute:
        """
        try:
            attr = self.attribute.get(custom_attribute)
        except MissingLimbModelAttributeError as e:
            LOGGER.warning(f'{e}')
            attr = self.attribute.add(custom_attribute)
        attr = self.attribute.set(custom_attribute)

    def get_dict(self, config: bool=True) -> dict:
        """
        This method generates a hierarchical structure dictionary that
        represents the limb and its children. The structure includes a
        dictionary for the limb and its child limbs, forming a tree-like
        representation.

        Args:
            config (optional): Indicates whether to include limb
            configuration data in the structure dictionary (default is True).

        Returns:
            dict: A hierarchical structure dictionary with limb and its
            children.
        """
        children = self.children
        children_key = PymonkEnum.CHILDREN_KEY  # 'children' str
        children_dicts_list = [_.get_dict(config=config) for _ in children]
        limb_dict = {children_key: children_dicts_list}
        if config:
            limb_dict.update(self.config)
        return {self.build_type: limb_dict}

    def get_default_local_position(self) -> List[float]:
        """
        Returns:
            default 3D vector models local position calculated from:
            limb settings offset + parent_length * parent_direction
        """
        check_type(self.model, MayaLimbModel)
        parent = self.parent
        check_type(self.parent.model, MayaLimbModel)
        offset = self.settings.offset
        parent_len = parent.length if parent else 0
        parent_direction = parent.direction if parent else [0, 0, 0]
        # get new child_pymel_limb position
        return [o + parent_len * pd for o, pd in zip(offset, parent_direction)]

    def get_switch_anim_recursive(
            self, return_limb: bool=False) -> Optional[Transform]:
        """

        Args:
            return_limb: set to True if you want to return the first
            pymel_limbs with a switch_anim instead of the switch_anim itself.

        Returns:
            item connected into given pymel_limbs's switch_anim,
            or recursively returns parent limbs' switch_anim.
        """
        switch_anim = self.elements.get_single(AttributeRegistry.SWITCH_ANIM)
        # switch_anim = self.switch_anim  # TODO - change inheritance order?

        if self.is_root:
            assert not switch_anim
            return None
        if switch_anim:
            return self if return_limb else switch_anim
        return self.parent.get_switch_anim_recursive(return_limb=return_limb)

    def delete_model(self):
        """
        Unlock, then delete given pymel limbs.
        """
        model = self.model
        LOGGER.info(f'Deleting {self} model: {model}...')
        pm.select(clear=True)
        pm.lockNode(model, lock=False)
        pm.delete(model)
        if pm.objExists(model):
            pm.lockNode(model, lock=True)
            for relative in pm.listRelatives(model, c=True):
                LOGGER.warning(f'{relative}')
            raise NotDeletedError(f' Cannot delete \'{model}\' as it has '
                                  'locked or read-only children.')

    def _delete_children(self, recursive: bool=False):
        LOGGER.info(f'Deleting {self} children...')
        for child in self.children:
            LOGGER.info(f'- child: {child}')
            child.delete(recursive=recursive)

    def _delete_buildable_elements(self):
        self.rig.delete()
        self.mod.delete()
        self.guide.delete()

    def _shared_delete(self, recursive: bool=False):
        if recursive:
            self._delete_children(recursive=recursive)  # delete children first
        self._delete_buildable_elements()  # delete self elements afterwards

    def delete(self, recursive: bool=None, protected_groups: bool=None):
        """
        Delete current limb.
        Args:
            protected_groups: Has no effect on MayaLimb.
            recursive: Set to True to recursively delete children limbs first.

        Returns:
            None
        """
        self._shared_delete(recursive)

        self.delete_model()
        self.progress.run_progress_handlers()
