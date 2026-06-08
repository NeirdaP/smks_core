import maya.api.OpenMaya as om2

from .new_attribute_settings import NewAttributeSettings
from .new_attribute_settings_utils import normalize_attribute


class Attribute:
    def __init__(self, node_name: str,
                 attribute_name: str | NewAttributeSettings):
        sel = om2.MSelectionList()
        sel.add(node_name)  # validates node exists and is unique

        # validates attribute exists
        normalized = normalize_attribute(attribute_name)
        sel.add(f"{node_name}.{normalized}")
        self.node = node_name
        self.attribute_name = attribute_name
        self._str = f"{self.node}.{self.attribute_name}"

    def __repr__(self):
        return self._str

    def __str__(self):
        return self._str
