from pymel.core import PyNode
from pymel.core.nodetypes import Transform

from smks_core.maya.attributes.attribute_types import BoolAttr
from smks_core.maya.attributes.custom_attribute import (
    CustomAttribute)


def root_model_is_valid(limb):
    assert limb.root.model == 'root_limb', (f'Expected limb.root equal to: '
                                            f'\'root_limb\', got: {limb.root}.')


def item_limb_property(attribute_name: str, item: Transform=None) -> property:
    """
    Create a settable property, triggering a Maya custom attribute on the limb.
    Args:
        attribute_name:
        item:

    Returns:
        New property
    """
    # is_model_attribute(attribute_name)

    @property
    def pro(self):
        return self.get_element(attribute_name)

    @pro.setter
    def pro(self, item):
        if item is None:
            model_attribute = BoolAttr(attribute_name)
            self.add_attribute(model_attribute)
        else:
            self.connect_single_element(item, attribute_name)
    return pro


def item_root_limb_property(attribute_name: CustomAttribute,
                            item: object = None) -> property:
    """
    Args:
        attribute_name:
        item:

    Returns:
        settable property instance, triggering a Maya custom attribute on root
        limb.

    """
    # is_model_attribute(attribute_name)

    @property
    def pro(self):
        root_model_is_valid(limb=self)  # TODO - Remove Later
        element = self.root.get_element(attribute_name)
        return element

    @pro.setter
    def pro(self, maya_node: PyNode):
        root_model_is_valid(limb=self)  # TODO - Remove Later
        if maya_node is None:
            self.root.add_attribute(attribute_name, multi=False)
        else:
            self.root.connect_single_element(maya_node, attribute_name)
    return pro
