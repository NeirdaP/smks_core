"""
Convenient module that provides functions to get user inputs through dialogs.
"""
# Standard libraries
from typing import Optional, Type, Dict, List

# Qtpy
from qtpy.QtGui import QColor
from qtpy.QtWidgets import QWidget

# Core
from smks_core.src.colors.enums import PrefColor
from smks_core.src.linguistics.english.morphology.plural import plural
from smks_core.src.logging.singletons import LOGGER

# Core - Qt
from smks_core.src.qt.colors.constants import LIGHT_SHIFT
from smks_core.src.qt.dialogs.input_dialogs.name_input_dialog import (
    NameInputDialog)
from smks_core.src.qt.utils import place_and_open_context_menu
from smks_core.src.qt.widgets.combo_boxes.sides_combo_box import SidesComboBox

# Core - Qt - Maya
from smks_core.src.maya_qt.constants import MAYA_ATTR_TYPE_TO_WIDGET

# Core - Maya
from smks_core.src.maya.enums import MayaColorName
from smks_core.src.maya.nodes.attributes.custom_attribute import (
    CustomAttribute)

# Pymonk
from smks_core.src.pymonk.core.maya.limbs.attributes.limb_attributes import (
    LimbAttribute)
from smks_core.src.pymonk.views.dialogs.change_limb_type_dialog import (
    ChangeLimbTypeDialog)
from smks_core.src.pymonk.views.context_menus.selection_context_menu import (
    SelectContextMenu)
from smks_core.src.pymonk.views.dialogs.mirror_limbs_dialog import (
    MirrorLimbsDialogRounded)
from smks_core.src.pymonk.views.widgets.limb_type_combo_box import (
    LimbTypeComboBox)


def get_asset_name_from_user(asset: str = Optional[str], parent: QWidget=None) -> str:
    """
    Run an InputDialog to ask the User to type a name
    Args:
        asset: asset_name
        parent: optional parent widget

    Returns:
        char name
    """
    name_dialog = NameInputDialog(title='Asset name',
                                  label_text='Enter asset name',
                                  text_value=asset, parent=parent)
    if name_dialog.exec_():
        asset_name = name_dialog.textValue()
        return asset_name
    else:
        raise NameError('Unable to get character name.')


def get_widget_type(attribute) -> Optional[Type[QWidget]]:
    """
    Args:
        attribute:

    Returns:
        Widget type base on given attribute
    """
    if attribute == LimbAttribute.SIDE:
        return SidesComboBox
    elif attribute == LimbAttribute.BUILD_TYPE:
        return LimbTypeComboBox
    widget = MAYA_ATTR_TYPE_TO_WIDGET.get(attribute.attribute_type)
    return widget


def reset_widgets(widgets: Dict[CustomAttribute, QWidget]):
    for limb_attribute, widget in widgets.items():
        widget.blockSignals(True)  # <--- Block all signals
        widget.setEnabled(False)
        widget.set_marked(False)
        try:
            widget.setChecked(False)
        except AttributeError:
            pass
        finally:
            widget.blockSignals(False)  # <--- Restore all signals

def get_user_custom_shapes():
    """
    TODO - Remove? (UNUSED)
    Ask user to choose if custom shapes should be mirrored
    Returns:

    """
    dialog = MirrorLimbsDialogRounded('Would you like to mirror custom shapes '
                                      'or keep circle with radius attribute '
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


def get_edge_color(state: bool):
    if state:
        color = QColor(*PrefColor.SOFT_YELLOW.value.as_int)
        return color, color.darker(LIGHT_SHIFT)
    color = QColor(*PrefColor.MAYA_BUTTON.value.as_int)
    return color, color.lighter(LIGHT_SHIFT)


def get_new_limb_type_from_user(limb_name, limb_color, build_type,
                                limb_label, parent: QWidget=None):
    dialog = ChangeLimbTypeDialog(limb_name, limb_color, build_type,
                                  limb_label, parent=parent)
    return dialog.exec_()


def get_message_from_limbs_and_guides(limbs: List[str], guides: List[str],
                                      nodes: List[str]):
    limbs_amount = len(limbs)
    guides_amount = len(guides)
    nodes_amount = len(nodes)

    limbs_message = f'{limbs_amount} limb{plural(limbs)}'
    guides_message = f'{guides_amount} guide{plural(guides)}'
    nodes_message = f'{nodes_amount} node{plural(nodes)}'
    multiple_message = f'{nodes_message} ({limbs_message}, {guides_message})'

    if limbs_amount and not guides_amount:
        message = _get_mode_message('Limbs', limbs_message)
    elif not limbs_amount and guides_amount:
        message = _get_mode_message('Guides', guides_message)
    elif not limbs_amount and not guides_amount and not nodes:
        message = _get_mode_message('Asset', None)
    elif not limbs_amount and not guides_amount and not nodes:
        message = _get_mode_message('Asset', multiple_message)
    else:
        message = _get_mode_message('Asset', multiple_message)
    return message


def _get_mode_message(mode: str, base_message: str=None):
    if base_message is None:
        base_message = 'Nothing'
    return f'{mode} Mode | {base_message} selected'


def get_message_from_limb_models(limb_models):
    amount = len(limb_models)
    message = f'{amount} limb{plural(limb_models)} selected'
    if amount == 1:
        return limb_models[0]  # exactly one limb selected
    elif amount > 1:
        return f'{message}...'  # more than 1 limb selected


def get_limb_label_from_user(prefilled: str='',
                             parent: QWidget=None) -> Optional[str]:
    """
    Run an InputDialog to ask the User to type a custom limb label
    Args:
        prefilled: optional prefilled type name
        parent: optional parent widget

    Returns:
        User defined label str.
    """
    name_dialog = NameInputDialog(title='Limb label',
                                  label_text='Enter limb label',
                                  text_value=prefilled, parent=parent)
    if not name_dialog.exec_():
        return None

    custom_limb_type = name_dialog.textValue()
    return custom_limb_type
