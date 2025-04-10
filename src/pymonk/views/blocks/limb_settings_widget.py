from typing import Optional, Dict, Any, Callable, List

from qtpy.QtCore import Signal, Qt
from qtpy.QtWidgets import QWidget, QVBoxLayout, QGridLayout

from smks_core.src.linguistics.english.morphology.plural import plural
from smks_core.src.logging import LOGGER
from smks_core.src.maya.nodes.attributes.custom_attribute import (
    CustomAttribute)
from smks_core.src.pymonk.core.exceptions import PymonkException
from smks_core.src.pymonk.core.maya.eye_limb_attributes import EyeLimbAttribute
from smks_core.src.pymonk.core.maya.limb_attributes import LimbAttribute
from smks_core.src.qt.blocks.layouts.utils import (set_last_column_stretch,
                                                   no_column_stretch)
from smks_core.src.pymonk.views.utils import (get_widget_type,
                                              reset_widgets,
                                              LimbAttributeChange)

from smks_core.src.qt.utils import set_widget_value, mark_widget
from smks_core.src.qt.widgets.buttons.check_button import CheckButton
from smks_core.src.qt.widgets.icons.smart_icon import SmartIcon
from smks_core.src.qt.widgets.labels.smart_label import SmartLabel


class LimbSettingsWidget(QWidget):
    """
    Class of a QDialog with builtin widget and methods to display a filterable
    list of items in a QListWidget, with a QPushButton connectable to a
    controller.
    """
    limbs_attribute_changed = Signal(LimbAttributeChange)

    def __init__(self, parent=None):
        super().__init__(parent=parent)

        self._widgets: Dict[CustomAttribute, QWidget] = {}
        self._labels: Dict[CustomAttribute, QWidget] = {}

        self.setWindowTitle('Limb settings dialog')

        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)

        self._limb_label = SmartLabel(parent=self)
        self._limb_label.setAlignment(Qt.AlignCenter)

        graph_attributes = (LimbAttribute.GRAPH_DIRECTION,
                            LimbAttribute.SECONDARY_GRAPH_DIRECTION)

        limb_attributes = (LimbAttribute.SIDE,
                           LimbAttribute.AIM_VECTOR,
                           LimbAttribute.UP_VECTOR,
                           LimbAttribute.SEGMENTS,
                           LimbAttribute.RIG_MODE)

        option_attributes = (LimbAttribute.AUTO_MIRROR,
                             LimbAttribute.AUTO_FOLLOW,
                             LimbAttribute.LEFT_HANDED,
                             LimbAttribute.GEOMETRIES_VISIBILITY_SWITCH)

        fk_attributes = (LimbAttribute.ADD_FK,
                         LimbAttribute.FK_PARENT_SWITCH,
                         LimbAttribute.FK_ORIENT_SWITCH,
                         LimbAttribute.IS_FK_CHAIN)

        ik_attributes = (LimbAttribute.ADD_IK,
                         LimbAttribute.IK_PARENT_SWITCH)

        ribbon_attributes = (LimbAttribute.ADD_RIBBON,
                             LimbAttribute.ADD_MID_ANIMS,
                             LimbAttribute.SECTIONS)

        eye_attributes = (EyeLimbAttribute.CARTOON_STYLE,
                          EyeLimbAttribute.HERGE_STYLE)

        graph_layout = self._get_label_grid_layout(graph_attributes)
        limb_layout = self._get_label_grid_layout(limb_attributes)
        option_layout = self._get_option_grid_layout(option_attributes)
        fk_layout = self._get_option_grid_layout(fk_attributes)
        ik_layout = self._get_option_grid_layout(ik_attributes)
        ribbon_layout = self._get_ribbon_layout(ribbon_attributes)
        eye_attributes = self._get_option_grid_layout(eye_attributes)

        main_layout.addWidget(self._limb_label)
        main_layout.addLayout(graph_layout)
        main_layout.addLayout(limb_layout)
        main_layout.addLayout(option_layout)
        main_layout.addLayout(fk_layout)
        main_layout.addLayout(ik_layout)
        main_layout.addLayout(ribbon_layout)
        main_layout.addLayout(eye_attributes)
        main_layout.addStretch(1)

        self.setLayout(main_layout)

    # region Public Methods
    def set_limb_label_from_limb_models(self, limb_models: List[str]):
        amount = len(limb_models)

        message = f'{amount} limb{plural(limb_models)} selected'
        if amount == 1:
            message = limb_models[0]  # exactly one limb selected
        elif amount > 1:
            message = f'{message}...'  # more than 1 limb selected

        self._limb_label.set_marked(amount > 1)  # mark when superior to 1
        self._limb_label.setText(message)

    def set_widgets_value_from_dict(
            self, common_settings_dict: Dict[CustomAttribute, Any]):
        # print_dict(common_settings_dict, 'common_settings_dict')

        reset_widgets(self._labels)
        reset_widgets(self._widgets)

        for limb_attribute, widget in self._widgets.items():
            if widget:
                widget.setEnabled(False)

        for limb_attribute, value_set in common_settings_dict.items():
            if len(value_set) == 1:
                value = next(iter(value_set))  # get single element in the set
            else:
                LOGGER.warning(f'More than one value has been found for '
                               f'{limb_attribute}')
                value = None

            widget = self._widgets.get(limb_attribute)
            label = self._labels[limb_attribute]
            if widget is None:
                widget = label
            else:
                label.setEnabled(True)

            if value is None:
                mark_widget(widget)
            else:
                set_widget_value(widget, value)
    # endregion

    # region Private Methods
    @property
    def _callbacks(self) -> Dict[CustomAttribute, Callable]:
        """LimbAttribute to Signal mapping"""
        return {
            LimbAttribute.AUTO_FOLLOW: self._handle_auto_follow_changed,
            LimbAttribute.AUTO_MIRROR: self._handle_auto_mirror_changed,
            LimbAttribute.LEFT_HANDED: self._handle_left_handed_changed,
            LimbAttribute.ADD_FK: self._handle_add_fk_changed,
            LimbAttribute.IS_FK_CHAIN: self._handle_is_fk_chain_changed,
            LimbAttribute.ADD_IK: self._handle_add_ik_changed,
            LimbAttribute.FK_ORIENT_SWITCH:
                self._handle_fk_orient_switch_changed,
            LimbAttribute.FK_PARENT_SWITCH:
                self._handle_fk_parent_switch_changed,
            LimbAttribute.IK_PARENT_SWITCH:
                self._handle_ik_parent_switch_changed,
            LimbAttribute.ADD_RIBBON: self._handle_add_ribbon_changed,
            LimbAttribute.ADD_MID_ANIMS: self._handle_add_mid_anims_changed,
            LimbAttribute.GEOMETRIES_VISIBILITY_SWITCH:
                             self._handle_geometries_visibility_switch_changed,
            LimbAttribute.SEGMENTS: self._handle_segments_changed,
            LimbAttribute.RIG_MODE: self._handle_rig_mode_changed,
            LimbAttribute.SECTIONS: self._handle_sections_changed,
            LimbAttribute.AIM_VECTOR: self._handle_aim_vector_changed,
            LimbAttribute.UP_VECTOR: self._handle_up_vector_changed,
            LimbAttribute.GRAPH_DIRECTION:
                self._handle_graph_direction_changed,
            LimbAttribute.SECONDARY_GRAPH_DIRECTION:
                             self._handle_secondary_graph_direction_changed,
            LimbAttribute.SIDE: self._handle_side_changed,
            EyeLimbAttribute.CARTOON_STYLE: self._handle_cartoon_style_changed,
            EyeLimbAttribute.HERGE_STYLE: self._handle_herge_style_changed,
        }

    def _get_button_from_attribute(self, attribute: CustomAttribute):
        icon = SmartIcon(str(attribute))
        button = CheckButton(icon=icon,
                             callback=self._callbacks[attribute],
                             parent=self)
        button.setToolTip(attribute.tooltip)
        self._register_attribute_button(attribute, button)
        return button

    def _get_label_grid_layout(self, attributes):
        layout = QGridLayout()
        first_column = 0
        last_column = 1
        for row, attribute in enumerate(attributes):
            label_button = self._get_button_from_attribute(attribute)
            widget = self._get_widget_from_attribute(attribute)
            if widget:
                label_button.set_clickable(False)
            layout.addWidget(label_button, row, first_column)
            layout.addWidget(widget, row, last_column)

        set_last_column_stretch(layout, last_column)
        return layout

    @no_column_stretch
    def _get_option_grid_layout(self, attributes):
        layout = QGridLayout()
        for i, attribute in enumerate(attributes):
            label_button = self._get_button_from_attribute(attribute)
            layout.addWidget(label_button, 0, i)
        return layout

    def _get_widget_from_attribute(
            self, attribute: CustomAttribute) -> Optional[QWidget]:
        widget_type = get_widget_type(attribute)
        if not widget_type:
            return None

        widget = widget_type(parent=self)
        if attribute == LimbAttribute.RIG_MODE:
            _min, _max = attribute.min_value, attribute.max_value
            widget.setRange(_min, _max)

        self._register_attribute_widget(attribute, widget)
        return widget

    def _get_ribbon_layout(self, attributes):
        layout = QGridLayout()
        last_column = None
        for i, attribute in enumerate(attributes):
            label_button = self._get_button_from_attribute(attribute)
            layout.addWidget(label_button, 0, i)
            if attribute == LimbAttribute.SECTIONS:
                widget = self._get_widget_from_attribute(attribute)
                last_column = i + 1
                layout.addWidget(widget, 0, i + 1)
        set_last_column_stretch(layout, last_column)
        return layout

    def _register_attribute_button(self, attribute: CustomAttribute,
                                   button: CheckButton):
        if attribute in self._labels.keys():
            raise PymonkException(f'Attribute: {attribute} has already been '
                                  f'added to self.labels.')
        self._labels[attribute] = button

    def _register_attribute_widget(self, attribute: CustomAttribute,
                                   widget: QWidget):
        if attribute in self._widgets.keys():
            raise PymonkException(f'Attribute: {attribute} has already been '
                                  f'added to self.widgets.')
        # ToolTip
        widget.setToolTip(attribute.tooltip)

        # Callback/Signal
        callback: Callable = self._callbacks[attribute]
        widget.main_signal.connect(callback)
        self._widgets[attribute] = widget

    def _handle_auto_follow_changed(self, value):
        self.limbs_attribute_changed.emit(
                LimbAttributeChange(LimbAttribute.AUTO_FOLLOW, value))

    def _handle_auto_mirror_changed(self, value):
        self.limbs_attribute_changed.emit(
                LimbAttributeChange(LimbAttribute.AUTO_MIRROR, value))

    def _handle_left_handed_changed(self, value):
        self.limbs_attribute_changed.emit(
                LimbAttributeChange(LimbAttribute.LEFT_HANDED, value))

    def _handle_add_fk_changed(self, value):
        self.limbs_attribute_changed.emit(
                LimbAttributeChange(LimbAttribute.ADD_FK, value))

    def _handle_is_fk_chain_changed(self, value):
        self.limbs_attribute_changed.emit(
                LimbAttributeChange(LimbAttribute.IS_FK_CHAIN, value))

    def _handle_add_ik_changed(self, value):
        self.limbs_attribute_changed.emit(
                LimbAttributeChange(LimbAttribute.ADD_IK, value))

    def _handle_fk_orient_switch_changed(self, value):
        self.limbs_attribute_changed.emit(
                LimbAttributeChange(LimbAttribute.FK_ORIENT_SWITCH, value))

    def _handle_fk_parent_switch_changed(self, value):
        self.limbs_attribute_changed.emit(
                LimbAttributeChange(LimbAttribute.FK_PARENT_SWITCH, value))

    def _handle_ik_parent_switch_changed(self, value):
        self.limbs_attribute_changed.emit(
                LimbAttributeChange(LimbAttribute.IK_PARENT_SWITCH, value))

    def _handle_add_ribbon_changed(self, value):
        self.limbs_attribute_changed.emit(
                LimbAttributeChange(LimbAttribute.ADD_RIBBON, value))

    def _handle_add_mid_anims_changed(self, value):
        self.limbs_attribute_changed.emit(
                LimbAttributeChange(LimbAttribute.ADD_MID_ANIMS, value))

    def _handle_geometries_visibility_switch_changed(self, value):
        self.limbs_attribute_changed.emit(
                LimbAttributeChange(LimbAttribute.GEOMETRIES_VISIBILITY_SWITCH,
                                    value))

    def _handle_segments_changed(self, value):
        self.limbs_attribute_changed.emit(
                LimbAttributeChange(LimbAttribute.SEGMENTS, value))

    def _handle_rig_mode_changed(self, value):
        self.limbs_attribute_changed.emit(
                LimbAttributeChange(LimbAttribute.RIG_MODE, value))

    def _handle_sections_changed(self, value):
        self.limbs_attribute_changed.emit(
                LimbAttributeChange(LimbAttribute.SECTIONS, value))

    def _handle_aim_vector_changed(self, value):
        self.limbs_attribute_changed.emit(
                LimbAttributeChange(LimbAttribute.AIM_VECTOR, value))

    def _handle_up_vector_changed(self, value):
        self.limbs_attribute_changed.emit(
                LimbAttributeChange(LimbAttribute.UP_VECTOR, value))

    def _handle_graph_direction_changed(self, value):
        self.limbs_attribute_changed.emit(
                LimbAttributeChange(LimbAttribute.GRAPH_DIRECTION, value))

    def _handle_secondary_graph_direction_changed(self, value):
        self.limbs_attribute_changed.emit(LimbAttributeChange(
                LimbAttribute.SECONDARY_GRAPH_DIRECTION, value))

    def _handle_side_changed(self, value):
        self.limbs_attribute_changed.emit(
                LimbAttributeChange(LimbAttribute.SIDE, value))

    def _handle_cartoon_style_changed(self, value):
        self.limbs_attribute_changed.emit(
                LimbAttributeChange(EyeLimbAttribute.CARTOON_STYLE, value))

    def _handle_herge_style_changed(self, value):
        self.limbs_attribute_changed.emit(
                LimbAttributeChange(EyeLimbAttribute.HERGE_STYLE, value))
    # endregion
