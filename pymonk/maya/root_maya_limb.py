from pymel.core.nodetypes import Transform

from smks_core.logging import LOGGER
from smks_core.pymonk.exceptions import MissingLimbModelAttributeError
from smks_core.pymonk.maya.maya_limb import MayaLimb
from smks_core.pymonk.limbs.root_mixin import RootMixin
from smks_core.pymonk.maya.attribute_registry import AttributeRegistry
from smks_core.pymonk.maya.limb_model_decorators import unlock_model


class RootMayaLimb(MayaLimb, RootMixin):
    def __init__(self, maya_limb_model):
        super().__init__(maya_limb_model)

    @property
    def asset_name(self) -> str:
        return self.get_model_attribute_value(AttributeRegistry.ASSET_NAME)

    @property
    def msh_grp(self) -> Transform:
        return self.get_element(AttributeRegistry.MSH_GRP)

    @asset_name.setter
    @unlock_model
    def asset_name(self, new_name):
        self.set_model_attribute_value(AttributeRegistry.ASSET_NAME, new_name)
        self.model.asset_name.set(lock=False)
        self.model.asset_name.set(new_name, lock=True)

    @property
    def background_path(self):
        try:
            return self.get_attribute_value(AttributeRegistry.BACKGROUND_PATH)
        except MissingLimbModelAttributeError:
            return None

    @background_path.setter
    def background_path(self, path):
        bg_attr_model = AttributeRegistry.BACKGROUND_PATH
        try:
            attr = self.get_attribute(bg_attr_model)
        except MissingLimbModelAttributeError:
            attr = self.add_limb_attribute(bg_attr_model)
            attr = self.get_attribute(bg_attr_model)
        attr.set(path)

    @property
    def background_pos(self):
        try:
            return self.get_attribute_value(AttributeRegistry.BACKGROUND_POS)
        except MissingLimbModelAttributeError:
            return None

    @background_pos.setter
    def background_pos(self, path):
        bg_attr_model = AttributeRegistry.BACKGROUND_POS
        try:
            attr = self.get_attribute(bg_attr_model)
            LOGGER.info(f'attr1: {attr}')
        except MissingLimbModelAttributeError:
            attr = self.add_limb_attribute(bg_attr_model)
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
