"""Visibility Switch."""
from qtpy import QtWidgets

from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.pymel.core.nodes.attributes.utils import \
    create_switch_attribute

from smks_core.src.qt.blocks.item_input_widget import ItemInputWidget
from smks_core.src.qt.widgets.buttons.smart_button import SmartButton
from smks_core.src.qt.widgets.icons.smart_icon import SmartIcon


class VisibilitySwitchModel(object):
    """VisibilitySwitch Model."""

    def __init__(self):
        """Constructor."""
        super().__init__()
        self.input_items = ''
        self.switch_holder = ''
        self.switch_name = ''
        self.switch_labels = ''


class VisibilitySwitchWidget(QtWidgets.QWidget):
    """Add Visibility Switch."""

    def __init__(self, controller, *args, **kwargs):
        """Constructor."""
        super().__init__(*args, **kwargs)
        self.controller = controller
        self.model = self.controller.model

        layout = QtWidgets.QVBoxLayout()

        self.input_items_holder = ItemInputWidget(
            label='input_items',
            transform_type='transform',
            multi=True,
            callback=self._update_input_items)

        self.switch_holder_holder = ItemInputWidget(
            label='switch_holder',
            transform_type='transform',
            callback=self._update_switch_holder)

        grid_layout = QtWidgets.QGridLayout()
        settings = (
            (
                'Switch Name',
                'Switch Attribute Name',
                self._update_switch_name,
                self.controller.switch_name
            ),
            (
                'Switch Labels',
                'Enum labels (Optionnal. Separate with ,)',
                self._update_switch_labels,
                self.controller.switch_labels
            )
        )

        for i, (label, tooltip, callback, model_var) in enumerate(settings):
            label = QtWidgets.QLabel(label)
            label.setToolTip(tooltip)
            line = QtWidgets.QLineEdit()
            line.setText(str(model_var))
            line.textChanged.connect(callback)
            grid_layout.addWidget(label, i, 0)
            grid_layout.addWidget(line, i, 1)

        button = SmartButton(self._create_visibility_switch,
                             icon=SmartIcon('visibility_switch'))

        layout.addWidget(self.input_items_holder)
        layout.addWidget(self.switch_holder_holder)
        layout.addLayout(grid_layout)
        layout.addWidget(button)
        layout.addStretch()

        self.setLayout(layout)

        self._initialize()

    def _initialize(self):
        self.input_items_holder.set(self.controller.input_items)
        self.switch_holder_holder.set(self.controller.switch_holder)

    def _update_switch_name(self, text):
        self.controller.switch_name = text
        LOGGER.debug(f'self.controller.switch_name: '
                     f'{self.controller.switch_name}')

    def _update_switch_labels(self, text):
        """Enter as many labels as input items selected. Separate with ':' ."""
        self.controller.switch_labels = text

        LOGGER.debug(f'self.controller.switch_labels: '
                     f'{self.controller.switch_labels}')

    def _update_input_items(self):
        self.controller.input_items = self.input_items_holder.get()
        LOGGER.debug(self.controller.input_items)

    def _update_switch_holder(self):
        self.controller.switch_holder = self.switch_holder_holder.get()

    def _create_visibility_switch(self):
        """
        Create Visibility Switch.

        Create a new custom attribute to control every given input's
        visibility.
        """
        LOGGER.debug(f'self.controller.input_items: '
                     f'{self.controller.input_items}')
        LOGGER.debug(f'self.controller.switch_holder: '
                     f'{self.controller.switch_holder}')
        LOGGER.debug(f'self.controller.switch_name: '
                     f'{self.controller.switch_name}')
        LOGGER.debug(f'self.controller.switch_labels: '
                     f'{self.controller.switch_labels}')

        inputs = [f'{_}.v' for _ in self.controller.input_items]
        labels = self.controller.switch_labels.split(',')

        create_switch_attribute(master_item=self.controller.switch_holder,
                                attr_name=self.controller.switch_name,
                                inputs=inputs,
                                labels=labels)
