"""
Constant dictionary to offer a convenient way to get the appropriate custom
QWidget to display and interact with common Maya attribute types.
"""

# Maya - Attributes
from smks_core.src.maya.core.nodes.attributes.enums import MayaAttributeType

# Core - Qt - Widgets
from smks_core.src.qt.widgets.combo_boxes.axis_2d_combo_box import (
    Axis2DComboBox)
from smks_core.src.qt.widgets.combo_boxes.axis_combo_box import AxisComboBox
from smks_core.src.qt.widgets.combo_boxes.sides_combo_box import SidesComboBox
from smks_core.src.qt.widgets.spin_boxes.smart_spin_box import SmartSpinBox


MAYA_ATTR_TYPE_TO_WIDGET = {
    # MayaAttributeType.BOOL  : CheckButton,
    # MayaAttributeType.BOOL  : QcheckBox,
    MayaAttributeType.SHORT : SmartSpinBox,
    MayaAttributeType.SHORT2: Axis2DComboBox,
    MayaAttributeType.SHORT3: AxisComboBox,
    MayaAttributeType.STRING: SidesComboBox
}


NODE_EDITOR_NAME = 'Node Editor'
CHANNEL_BOX_LAYER_EDITOR = "ChannelBoxLayerEditor"
