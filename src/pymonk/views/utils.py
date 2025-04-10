"""
Convenient module that provides functions to get user inputs through dialogs.
"""

from typing import Optional, Type, Dict, Any

from qtpy.QtGui import QColor
from qtpy.QtCore import QObject
from qtpy.QtWidgets import QWidget

from smks_core.src.colors.enums import PrefColor
from smks_core.src.logging import LOGGER
from smks_core.src.maya.enums import MayaColorName
from smks_core.src.maya.nodes.attributes.custom_attribute import (
    CustomAttribute)
from smks_core.src.maya_qt.constants import MAYA_ATTR_TYPE_TO_WIDGET
from smks_core.src.pymonk.core.maya.limb_attributes import LimbAttribute
from smks_core.src.qt.colors.constants import LIGHT_SHIFT
from smks_core.src.qt.utils import place_and_open_context_menu
from smks_core.src.pymonk.views.context_menus.selection_context_menu import (
    SelectContextMenu)

from smks_core.src.pymonk.views.dialogs.mirror_limbs_dialog import (
    MirrorLimbsDialog)
from smks_core.src.pymonk.views.dialogs.name_input_dialog import (
    NameInputDialog)
from smks_core.src.pymonk.views.widgets.limb_type_combo_box import (
    LimbTypeComboBox)

from smks_core.src.qt.widgets.combo_boxes.sides_combo_box import SidesComboBox


def get_asset_name(asset: str = Optional[str], parent: QWidget=None) -> str:
    """
    Run an InputDialog to ask the User to type a name
    Args:
        asset: asset_name
        parent: optional parent widget

    Returns:
        char name
    """
    name_dialog = NameInputDialog(name=asset, parent=parent)
    if name_dialog.exec_():
        asset_name = name_dialog.textValue()
        return asset_name
    else:
        raise NameError('Unable to get character name.')


def get_widget_type(attribute) -> Optional[Type[QWidget]]:
    if attribute == LimbAttribute.SIDE:
        return SidesComboBox
    elif attribute == LimbAttribute.BUILD_TYPE:
        return LimbTypeComboBox
    widget = MAYA_ATTR_TYPE_TO_WIDGET.get(attribute.attribute_type)
    return widget


def reset_widgets(widgets: Dict[CustomAttribute, QWidget]):
    for limb_attribute, widget in widgets.items():
        widget.setEnabled(False)
        widget.set_marked(False)
        try:
            widget.setChecked(False)
        except AttributeError:
            pass

def get_user_custom_shapes():
    """
    TODO - Remove? (UNUSED)
    Ask user to choose if custom shapes should be mirrored
    Returns:

    """
    dialog = MirrorLimbsDialog('Would you like to mirror custom shapes or '
                               'keep circle with radius attribute '
                               'instead?')
    result = dialog.exec_()
    LOGGER.info(f'result: {result}')
    if result:
        return result


def get_asset_structure_from_user(items, parent):
    """
    Ask user to select an asset_structure
    Returns:
        Selected asset_structure
    """
    menu = SelectContextMenu(items,
                             color=MayaColorName.YELLOW, parent=parent)
    # menu.set_controller(self)
    name = place_and_open_context_menu(menu)
    return name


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


def get_edge_color(state: bool):
    if state:
        color = QColor(*PrefColor.SOFT_YELLOW.value)
        return color, color.darker(LIGHT_SHIFT)
    color = QColor(*PrefColor.MAYA_BUTTON.value)
    return color, color.lighter(LIGHT_SHIFT)
