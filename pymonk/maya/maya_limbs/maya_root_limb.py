from pathlib import Path
from typing import List, Tuple, Optional

from pymel.core import Attribute
from pymel.core.nodetypes import Transform

from smks_core.logging import LOGGER
from smks_core.pymonk.exceptions import (LimbTypeError,
                                         MissingLimbModelAttributeError)
from smks_core.pymonk.maya.builders.limb_initializers.root_limb_initializer\
    import RootLimbInitializer
from smks_core.pymonk.maya.maya_limbs.maya_limb import MayaLimb
from smks_core.pymonk.maya.attribute_registry import AttributeRegistry


class MayaRootLimb(MayaLimb):
    def __init__(self, maya_limb_model):
        super().__init__(maya_limb_model)
        if not f'{maya_limb_model}' == 'root_limb':
            raise LimbTypeError(f'Expected root, got: {maya_limb_model}')

    def initialize(self, limb_settings):
        LOGGER.info(f'initializing: {self}')
        return RootLimbInitializer(self, limb_settings)

    @property
    def parent(self) -> None:
        return None

    @property
    def asset_name(self) -> str:
        return self.attribute.get_value(AttributeRegistry.ASSET_NAME)

    @asset_name.setter
    def asset_name(self, new_name):
        self.attribute.set(AttributeRegistry.ASSET_NAME, new_name)

    @property
    def background_path(self):
        try:
            return self.attribute.get_value(AttributeRegistry.BACKGROUND_PATH)
        except MissingLimbModelAttributeError:
            return None

    @background_path.setter
    def background_path(self, path: Path):
        bg_path_attr = AttributeRegistry.BACKGROUND_PATH
        attr = None
        try:
            attr = self.attribute.get(bg_path_attr)
        except MissingLimbModelAttributeError as e:
            LOGGER.warning(f'{e}')
            LOGGER.info(f'Adding attribute: {bg_path_attr} ...')
            attr = self.attribute.add(bg_path_attr)
            LOGGER.info(f'bg_path_attr: {attr}')
        attr.set(path)

    @property
    def background_pos(self) -> Optional[Tuple[int, int]]:
        try:
            return self.attribute.get_value(AttributeRegistry.BACKGROUND_POS)
        except MissingLimbModelAttributeError:
            return None

    @background_pos.setter
    def background_pos(self, path):
        bg_pos_attr = AttributeRegistry.BACKGROUND_POS
        try:
            attr = self.attribute.get(bg_pos_attr)
            LOGGER.info(f'attr1: {attr}')
        except MissingLimbModelAttributeError as e:
            LOGGER.warning(f'{e}')
            LOGGER.info(f'Adding attribute: {bg_pos_attr} ...')
            attr = self.attribute.add(bg_pos_attr)
            LOGGER.info(f'bg_pos_attr: {attr}')
        attr.set(path)

    @property
    def background_scale(self):
        try:
            return self.attribute.get_value(AttributeRegistry.BACKGROUND_SCALE)
        except MissingLimbModelAttributeError:
            return None

    @background_scale.setter
    def background_scale(self, scale):
        bg_scale_attr = AttributeRegistry.BACKGROUND_SCALE
        try:
            attr = self.attribute.get(bg_scale_attr)
            LOGGER.info(f'attr1: {attr}')
        except MissingLimbModelAttributeError as e:
            LOGGER.warning(f'{e}')
            LOGGER.info(f'Adding attribute: {bg_scale_attr} ...')
            attr = self.attribute.add(bg_scale_attr)
            LOGGER.info(f'bg_scale_attr: {attr}')
        attr.set(scale)

    # Elements
    @property
    def rig_root_grp(self):
        return self.elements.get_single(AttributeRegistry.RIG_ROOT_GRP)

    @property
    def limbs_grp(self) -> Transform:
        return self.elements.get_single(AttributeRegistry.LIMBS_GRP)
    @property
    def msh_grp(self) -> Transform:
        return self.elements.get_single(AttributeRegistry.MSH_GRP)

    @property
    def global_mod_grps(self):
        return self.elements.get_multi(AttributeRegistry.GLOBAL_MOD_GRPS)

    @property
    def system_grp(self) -> Transform:
        return self.elements.get_single(AttributeRegistry.SYSTEM_GRP)

    @property
    def protected_groups(self) -> List[Transform]:
        return self.elements.get_multi(AttributeRegistry.PROTECTED_ELEMENTS)

    @property
    def guides_grp(self) -> Transform:
        return self.elements.get_single(AttributeRegistry.GUIDES_GRP)

    @property
    def guide_joints_grp(self):
        return self.elements.get_single(AttributeRegistry.GUIDE_JOINTS_GRP)

    @property
    def guide_locks_grp(self):
        return self.elements.get_single(AttributeRegistry.GUIDE_LOCKS_GRP)

    @property
    def guide_helpers_grp(self) -> Transform:
        return self.elements.get_single(AttributeRegistry.GUIDE_HELPERS_GRP)

    @property
    def anim_grp(self) -> Transform:
        return self.elements.get_single(AttributeRegistry.ANIM_GRP)

    @property
    def fly_controller(self) -> Transform:
        fk_anims = self.fk_anims
        if fk_anims and len(fk_anims) > 2:
            return fk_anims[2]

    @property
    def last_root_controller(self) -> Transform:
        fk_anims = self.fk_anims
        if fk_anims:
            return fk_anims[-1]

    @property
    def global_scale_null(self) -> Transform:
        return self.elements.get_single(AttributeRegistry.GLOBAL_SCALE_NULL)

    @property
    def scale_attr(self) -> Attribute:
        return self.global_scale_null.sy

    def delete(self, recursive: bool=None, protected_groups: bool=None):
        """
        Delete current limb.
        Args:
            protected_groups: Set to True to delete protected groups.
            recursive: Set to True to recursively delete children limbs first.

        Returns:
            None
        """
        self._shared_delete(recursive)

        if protected_groups:
            self.rig.delete_protected_groups()

        self.progress.run_progress_handlers()
