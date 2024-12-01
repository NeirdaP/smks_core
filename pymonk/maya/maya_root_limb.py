from pymel.core.nodetypes import Transform

from smks_core.logging import LOGGER
from smks_core.pymonk.exceptions import (MissingLimbModelAttributeError,
                                         LimbTypeError)
from smks_core.pymonk.maya.maya_limb import MayaLimb
from smks_core.pymonk.maya.attribute_registry import AttributeRegistry
from smks_core.pymonk.maya.maya_root_limb_attribute_manager import (
    MayaRootLimbAttributeManager)


class MayaRootLimb(MayaLimb):
    def __init__(self, maya_limb_model):
        super().__init__(maya_limb_model)
        if not self.is_root:
            raise LimbTypeError(f'Expected root, got: {maya_limb_model}')

    @property
    def attribute(self):
        if self._attribute is None:
            self._attribute = MayaRootLimbAttributeManager(self)
        return self._attribute

    # Attributes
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
            return self.get_attribute_value(AttributeRegistry.BACKGROUND_SCALE)
        except MissingLimbModelAttributeError:
            return None

    @background_scale.setter
    def background_scale(self, pos):
        bg_attr_model = AttributeRegistry.BACKGROUND_SCALE
        try:
            attr = self.get_attribute(bg_attr_model)
            LOGGER.info(f'attr1: {attr}')
        except MissingLimbModelAttributeError:
            attr = self.add_limb_attribute(bg_attr_model)
            LOGGER.info(f'attr2: {attr}')
        attr.set(pos)

    # Elements
    @property
    def msh_grp(self) -> Transform:
        return self.elements.get_single(AttributeRegistry.MSH_GRP)
