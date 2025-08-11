# Standard Libraries
from typing import Any

# Qtpy
from qtpy.QtCore import QObject


class ItemChange(QObject):
    """
    Encapsulation QObject that allows using a single signal for any type of
    passed value, without breaking QSignal type safe behavior.
    Emitted by LimbSettingsWidget with its limbs_attribute_changed QSignal
    for MayaLimb Attribute change event.
    """
    def __init__(self, value: Any):
        super().__init__()
        self.value = value  # Any type
