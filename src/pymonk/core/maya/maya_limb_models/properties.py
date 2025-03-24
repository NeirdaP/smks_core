from pymel.core import PyNode
from pymel.core.nodetypes import Transform

from smks_core.src.maya.nodes.attributes.attribute_types import BoolAttr
from smks_core.src.maya.nodes.attributes.custom_attribute import CustomAttribute
from smks_core.src.pymonk.core.maya.maya_limb_models.maya_root_limb_model import \
    root_model_is_valid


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
        return self.limb.elements.get_single(attribute_name)

    @pro.setter
    def pro(self, item):
        limb = self.limb
        if item is None:
            limb.attribute.add(BoolAttr(attribute_name))
        else:
            limb.elements.connect.single(item, attribute_name)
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
        limb = self.limb
        root = limb.root
        root_limb_model = limb.root.model
        root_model_is_valid(root_limb_model)  # TODO - Remove Later
        element = root.elements.get_single(attribute_name)
        return element

    @pro.setter
    def pro(self, maya_node: PyNode):
        limb = self.limb
        root = limb.root
        root_limb_model = limb.root.model
        root_model_is_valid(root_limb_model)  # TODO - Remove Later

        if maya_node is None:
            root.attribute.add(attribute_name, multi=False)
        else:
            root.elements.connect.single(maya_node, attribute_name)
    return pro
