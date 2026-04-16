from __future__ import annotations

from qtpy.QtGui import QIcon
from qtpy.QtWidgets import QWidget, QVBoxLayout
from qtpy.QtCore import Signal

from smks_core.src.maya.core.nodes.enums import MayaNode
from smks_core.src.maya.core.nodes.dag.transforms.enums import MayaXform
from smks_core.src.smks_utils.python import check_type
from smks_core.src.qt.blocks.item_input_widget._controller import (
    _ItemInputWidgetController)
from smks_core.src.qt.blocks.item_input_widget._model import (
    _ItemInputWidgetModel)
from smks_core.src.qt.blocks.item_input_widget._widget import _ItemInputWidget
from smks_core.src.qt.signals import ItemChange




class ItemInputWidget(QWidget):
    item_changed = Signal(ItemChange)
    items_changed = Signal(list)

    def __init__(
            self, icon: str | QIcon=None,
            transform_type: MayaXform | tuple[MayaXform, ...] |
                            list[MayaXform]=None,
            shape_type: MayaNode | tuple[MayaNode, ...] | list[MayaNode]=None,
            attribute_type: bool = False,
            label: str=None,
            multi: bool=False,
            button_left=False,
            parent=None):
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

        if transform_type:
            # transform_type = self._convert_to_str(transform_type)
            self.set_transform_type(transform_type)

        if shape_type:
            if isinstance(shape_type, MayaNode):
                self._get_str_type(shape_type)
            elif isinstance(shape_type, (tuple, list)):
                shape_type = [self._get_str_type(_) for _ in shape_type]
            self.set_shape_type(shape_type)

        if attribute_type:
            check_type(attribute_type, bool, 'attribute_type')
            self.set_attribute_type(attribute_type)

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

    def set_transform_type(self, transform_type: MayaXform |
                                                 tuple[MayaXform, ...] |
                                                 list[MayaXform]):
        self._controller.set_transform_type(transform_type)

    def set_shape_type(self, shape_type):
        self._controller.set_shape_type(shape_type)

    def set_attribute_type(self, attribute_type: bool):
        self._controller.set_attribute_type(attribute_type)

    # region Private Methods
    @staticmethod
    def _get_str_type(item_type: str | MayaNode):
        if isinstance(item_type, str):
            return item_type
        elif isinstance(item_type, MayaNode):
            return item_type.value
        else:
            raise TypeError(f'Expected str or MayaNode, got: {item_type} of '
                            f'type: {type(item_type)}')

    @classmethod
    def _convert_to_str(
            cls,
            transform_type: MayaNode | list[MayaNode] | tuple[MayaNode, ...]):
        if isinstance(transform_type, MayaNode):
            return cls._get_str_type(transform_type)
        elif isinstance(transform_type, (tuple, list)):
            return [cls._get_str_type(_) for _ in transform_type]

    # def _handle_item_changed(self, value):
    #     print(f'value: {value}')
    #
    # def _handle_items_changed(self, value):
    #     print(f'value: {value}')

    # endregion