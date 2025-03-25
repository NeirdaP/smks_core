from qtpy.QtWidgets import QWidget, QVBoxLayout
from qtpy.QtCore import Signal

from smks_core.src.qt.blocks.item_input_widget._signals import ItemChange
from smks_core.src.qt.blocks.item_input_widget._widget import _ItemInputWidget
from smks_core.src.qt.blocks.item_input_widget._controller import (
    _ItemInputWidgetController)
from smks_core.src.qt.blocks.item_input_widget._model import (
    _ItemInputWidgetModel)


class _ItemInputFacade(QWidget):
    item_changed = Signal(ItemChange)
    items_changed = Signal(list)

    def __init__(self, icon=None, item_type=None, label=None, multi=False,
                 button_left=False, parent=None):
        super().__init__(parent=parent)
        self._model = _ItemInputWidgetModel(multi=multi)

        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)
        widget = _ItemInputWidget(label, button_left, parent=self)
        main_layout.addWidget(widget)

        self._controller = _ItemInputWidgetController(self._model, widget)
        self._controller.item_changed.connect(self.item_changed.emit)
        self._controller.items_changed.connect(self.items_changed.emit)
        self.setLayout(main_layout)

        if icon:
            self.set_icon(icon)
        else:
            self.set_icon(self._model.icon_name)

        if item_type:
            self.set_item_type(item_type)

    @property
    def instances(self):
        return self._model.instances

    @property
    def instance(self):
        return self._model.instance

    @property
    def multi(self):
        return self._model.multi

    def set_icon(self, icon):
        self._controller.set_icon(icon)

    def set_item_type(self, item_type):
        self._controller.set_item_type(item_type)

    # def _handle_item_changed(self, value):
    #     print(f'value: {value}')
    #
    # def _handle_items_changed(self, value):
    #     print(f'value: {value}')
