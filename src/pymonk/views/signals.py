from typing import Any

from PySide2.QtCore import QObject

from smks_core.src.maya.nodes.attributes.custom_attribute import \
    CustomAttribute


class LimbAttributeChange(QObject):
    """
    Encapsulation QObject that allows using a single signal for any type of
    passed value, without breaking QSignal type safe behavior.
    Emitted by LimbSettingsWidget with its limbs_attribute_changed QSignal
    for MayaLimb Attribute change event.
    """
    def __init__(self, attribute: CustomAttribute, value: Any):
        super().__init__()
        self.attribute = attribute
        self.value = value  # Any type
