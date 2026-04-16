from __future__ import annotations

from qtpy.QtWidgets import QWidget, QVBoxLayout, QGridLayout
from qtpy.QtCore import Signal

from smks_core.src.pymel.core.nodes.attributes.utils import set_default_value
from smks_core.src.models.extendable_model import ExtendableModel
from smks_core.src.qt.blocks.item_input_widget import ItemInputWidget
from smks_core.src.qt.signals import ItemChange
from smks_core.src.qt.widgets.buttons.smart_button import SmartButton
from smks_core.src.qt.widgets.icons.smart_icon import SmartIcon


class AttributesVariationsWidgetModel(ExtendableModel):
    def __init__(self):
        super().__init__()
        self.source_attr = ''
        self.dest_attr = ''


class AttributesVariationsWidget(QWidget):
    """Report Attributes Widget."""

    source_item_changed = Signal(ItemChange)
    dest_item_changed = Signal(ItemChange)

    def __init__(self, parent=None):
        """Constructor."""
        super().__init__(parent=parent)

        self.setLayout(QVBoxLayout())

        sub_layout = QGridLayout()

        self.source_attr_holder = ItemInputWidget(icon='export',
                                                  attribute_type=True)
        self.source_attr_holder.item_changed.connect(self.source_item_changed)
        self.dest_attr_holder = ItemInputWidget(label=' -> ', icon='import',
                                                attribute_type=True)
        self.dest_attr_holder.item_changed.connect(self.dest_item_changed)


        self.get_attribute_variations_btn = SmartButton(icon=SmartIcon(
            'variation'))
        self.set_default_value_btn = SmartButton(icon=SmartIcon(
            'default'))

        self.blend_attributes_btn = SmartButton(icon=SmartIcon(
            'blend_attributes'))

        sub_layout.addWidget(self.source_attr_holder, 0, 0)
        sub_layout.addWidget(self.dest_attr_holder, 0, 1)
        sub_layout.addWidget(self.get_attribute_variations_btn, 1, 0)
        sub_layout.addWidget(self.set_default_value_btn, 2, 0)

        self.layout().addLayout(sub_layout)
        self.layout().addWidget(self.blend_attributes_btn)

#  ____                            _   _
# |  _ \ _ __ ___  _ __   ___ _ __| |_(_) ___  ___
# | |_) | '__/ _ \| '_ \ / _ \ '__| __| |/ _ \/ __|
# |  __/| | | (_) | |_) |  __/ |  | |_| |  __/\__ \
# |_|   |_|  \___/| .__/ \___|_|   \__|_|\___||___/
#                 |_|
    @property
    def use_explicit_long_names(self):
        return self.explicit_name_box.state()

    @property
    def source_attr(self):
        return self.source_attr_holder.get()

    @property
    def dest_attr(self):
        return self.dest_attr_holder.get()

#  ____       _            _         __  __      _   _               _
# |  _ \ _ __(_)_   ____ _| |_ ___  |  \/  | ___| |_| |__   ___   __| |___
# | |_) | '__| \ \ / / _` | __/ _ \ | |\/| |/ _ \ __| '_ \ / _ \ / _` / __|
# |  __/| |  | |\ V / (_| | ||  __/ | |  | |  __/ |_| | | | (_) | (_| \__ \
# |_|   |_|  |_| \_/ \__,_|\__\___| |_|  |_|\___|\__|_| |_|\___/ \__,_|___/
    def set_controller(self):
        raise DeprecationWarning('Please use signals instead.')
        self.source_attr_holder.set(controller.source_attr)
        self.dest_attr_holder.set(controller.dest_attr)

        self.get_attribute_variations_btn.subscribe(
            controller.get_attribute_variations)
        self.set_default_value_btn.subscribe(set_default_value)
        self.blend_attributes_btn.subscribe(controller.blend_attributes)

    def update_source_attr(self):
        """Update Source Attribute."""
        self.controller.source_attr = self.source_attr_holder.get()

    def update_dest_attr(self):
        """Update Destination Attribute."""
        self.controller.dest_attr = self.dest_attr_holder.get()
