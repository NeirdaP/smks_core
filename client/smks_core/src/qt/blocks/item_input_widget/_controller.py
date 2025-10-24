from typing import List, Union

from pymel.core import PyNode

from qtpy.QtCore import Signal, QObject
from qtpy.QtGui import QIcon

from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.maya.nodes.xforms.enums import MayaXform
from smks_core.src.smks_utils.python.object_types import check_type
from smks_core.src.qt.blocks.item_input_widget._model import (
    _ItemInputWidgetModel)
from smks_core.src.qt.blocks.item_input_widget._widget import _ItemInputWidget

from smks_core.src.qt.signals import ItemChange
from smks_core.src.qt.widgets.icons.smart_icon import SmartIcon


class _ItemInputWidgetController(QObject):
    item_changed = Signal(ItemChange)
    items_changed = Signal(list)

    def __init__(self, model: _ItemInputWidgetModel, view: _ItemInputWidget):
        super().__init__(parent=None)
        self._model = model
        self._view = view

        view.set_button_tool_tip(self._model.button_tooltip)
        view.button_clicked.connect(self._handle_button_clicked)

    @property
    def instances(self) -> List[PyNode]:
        return self._model.instances

    @property
    def instance(self) -> List[PyNode]:
        return self._model.instance

    @property
    def item_type(self):
        return self._model.transform_type

    def set_transform_type(
            self,
            transform_type: Union[MayaXform, tuple[MayaXform, ...],
            List[MayaXform]]):
        self._model.set_transform_type(transform_type)

    def set_shape_type(self, shape_type):
        self._model.set_shape_type(shape_type)

    def set_attribute_type(self, attribute_type: bool):
        self._model.set_attribute_type(attribute_type)

    def set_icon(self, icon: Union[str, QIcon]):
        if isinstance(icon, str):
            self._model.set_icon_name(icon)
            icon = SmartIcon(icon, parent=self)
        check_type(icon, QIcon, 'icon')
        self._view.set_icon(icon)

    # region Private Methods
    def _handle_button_clicked(self):
        self._model.update_instances_from_selection()
        instances = self._model.instances
        LOGGER.info(f'instances: {instances}')

        self._view.set_text(self._model.text)
        self._view.set_tool_tip(self._model.tooltip)
        if self._model.multi:
            LOGGER.info(f'Emitting items_changed with: {instances} of type: '
                        f'{instances}')
            self.items_changed.emit(instances)
        else:
            instance = self._model.instance
            LOGGER.info(f'Emitting item_changed with: {instance} of type: '
                        f'{type(instance)}')
            self.item_changed.emit(ItemChange(instance))
    # endregion
