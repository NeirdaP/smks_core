from pymel.core.nodetypes import Transform

from smks_core.logging import LOGGER
from smks_core.pymonk.exceptions import MissingLimbModelAttributeError
from smks_core.pymonk.maya.attribute_registry import AttributeRegistry
from smks_core.pymonk.maya.maya_limb_attribute_value_manager import (
    MayaLimbAttributeValueManager)


class MayaRootLimbAttributeManager(MayaLimbAttributeValueManager):
    def __init__(self, limb):
        super().__init__(limb)

    @property
    def asset_name(self) -> str:
        return self.get_value(AttributeRegistry.ASSET_NAME)

    @asset_name.setter
    def asset_name(self, new_name):
        self.set(AttributeRegistry.ASSET_NAME, new_name)

    @property
    def background_path(self):
        try:
            return self.get_value(AttributeRegistry.BACKGROUND_PATH)
        except MissingLimbModelAttributeError:
            return None

    @background_path.setter
    def background_path(self, path):
        bg_attr_model = AttributeRegistry.BACKGROUND_PATH
        attr = None
        try:
            attr = self.get(bg_attr_model)
        except MissingLimbModelAttributeError as e:
            LOGGER.warning(f'{e}')
            attr = self.add(bg_attr_model)
        attr = self.set(bg_attr_model)

    @property
    def background_pos(self):
        try:
            return self.get_value(AttributeRegistry.BACKGROUND_POS)
        except MissingLimbModelAttributeError:
            return None

    @background_pos.setter
    def background_pos(self, path):
        bg_attr_model = AttributeRegistry.BACKGROUND_POS
        try:
            attr = self.get(bg_attr_model)
            LOGGER.info(f'attr1: {attr}')
        except MissingLimbModelAttributeError:
            attr = self.add(bg_attr_model)
            LOGGER.info(f'attr2: {attr}')
        attr.set(path)

    @property
    def background_scale(self):
        try:
            return self.get_value(AttributeRegistry.BACKGROUND_SCALE)
        except MissingLimbModelAttributeError:
            return None

    @background_scale.setter
    def background_scale(self, pos):
        bg_attr_model = AttributeRegistry.BACKGROUND_SCALE
        try:
            attr = self.get(bg_attr_model)
            LOGGER.info(f'attr1: {attr}')
        except MissingLimbModelAttributeError:
            attr = self.add(bg_attr_model)
            LOGGER.info(f'attr2: {attr}')
        attr.set(pos)
