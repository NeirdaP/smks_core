from typing import List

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
    def background_path(self, path):
        bg_attr_model = AttributeRegistry.BACKGROUND_PATH
        attr = None
        try:
            attr = self.attribute.get(bg_attr_model)
        except MissingLimbModelAttributeError as e:
            LOGGER.warning(f'{e}')
            attr = self.attribute.add(bg_attr_model)
        attr = self.attribute.set(bg_attr_model)

    @property
    def background_pos(self):
        try:
            return self.attribute.get_value(AttributeRegistry.BACKGROUND_POS)
        except MissingLimbModelAttributeError:
            return None

    @background_pos.setter
    def background_pos(self, path):
        bg_attr_model = AttributeRegistry.BACKGROUND_POS
        try:
            attr = self.attribute.get(bg_attr_model)
            LOGGER.info(f'attr1: {attr}')
        except MissingLimbModelAttributeError:
            attr = self.attribute.add(bg_attr_model)
            LOGGER.info(f'attr2: {attr}')
        attr.set(path)

    @property
    def background_scale(self):
        try:
            return self.attribute.get_value(AttributeRegistry.BACKGROUND_SCALE)
        except MissingLimbModelAttributeError:
            return None

    @background_scale.setter
    def background_scale(self, pos):
        bg_attr_model = AttributeRegistry.BACKGROUND_SCALE
        try:
            attr = self.attribute.get(bg_attr_model)
            LOGGER.info(f'attr1: {attr}')
        except MissingLimbModelAttributeError:
            attr = self.attribute.add(bg_attr_model)
            LOGGER.info(f'attr2: {attr}')
        attr.set(pos)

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
