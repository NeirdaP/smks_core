"""Holders Module."""
from qtpy.QtCore import Signal
from qtpy.QtWidgets import QWidget, QGridLayout, QLineEdit, QLabel

from smks_core.src.exceptions import SelectionError
from smks_core.src.logging import LOGGER

from smks_core.src.maya.nodes.xforms.constants import PM_TRANSFORM_TYPES
from smks_core.src.linguistics.english.morphology.plural import (plural)
from smks_core.src.python.lists import get_list_as_string
from smks_core.src.python.object_types import check_types

from smks_core.src.qt.widgets.buttons.smart_button import SmartButton
from smks_core.src.qt.widgets.icons.smart_icon import SmartIcon


class ItemInputWidget(QWidget):
    """
    SmartHolder.

    Defines a set of QT Widgets that allows user to hold a specific object.
    """
    button_clicked = Signal()

    def __init__(self, icon='', label='', item_type='', button_left=False,
                 multi=False, parent=None):
        """Constructor."""
        super().__init__(parent=parent)
        self._icon = None
        self._label = None

        # Set item_type
        if not item_type:
            self.item_type = 'item'
        else:
            self.item_type = item_type

        self.multi = multi

        self.setLayout(QGridLayout())
        self.layout().setContentsMargins(0, 0, 0, 0)

        # Button
        icon_name = icon if icon else 'select'
        self._icon = SmartIcon(icon_name, parent=self)
        button_label = None if self._icon else '<<<'

        self.button = SmartButton(icon=self._icon, text=button_label,
                                  parent=self)
        self.button.clicked.connect(self.button_clicked.emit)

        self.button.setToolTip(self.button_tooltip)
        # Line
        self.line = QLineEdit('', parent=self)

        btn_col = 0 if button_left else 2
        label_col = 2 if button_left else 0

        self.layout().addWidget(self.button, 0, btn_col)
        self.layout().addWidget(self.line, 0, 1)
        # Label
        if label:
            self._label = QLabel(label, parent=self)
            self.layout().addWidget(self._label, 0, label_col)

        if self.item_type:
            self._set_tool_tip([])

    @property
    def button_tooltip(self) -> str:
        _plural = 's' * (self.multi is True)
        return f'Get selected item{_plural} of type: {self.item_type}.'

    def get_single_instance_from_instances(self, instances):
        if self.multi:
            raise AttributeError('Single item should not be called from a '
                                 'multi holder')
        if isinstance(instances, (list, tuple)):
            LOGGER.warning(f'instances is of type {type(instances)} '
                           f'but self.multi is {self.multi}')
            try:
                return instances[0]
            except Exception as e:
                LOGGER.warning(f'{str(e)}. Returning None')
                return None
        elif type(instances) in PM_TRANSFORM_TYPES:
            return instances
        elif type(instances) is float:
            return instances
        else:
            return None

    def get_text_from_instances(self, instances):
        if self.multi:
            item_type = self.item_type
            _plural = plural(instances, singular_noun=item_type)
            return f'{len(instances)} {item_type}{_plural}'
        else:
            instance = self.get_single_instance_from_instances(instances)
            return str(instance)

    def get_tooltip_from_instances(self, instances) -> str:
        if not instances:
            return f'Load selected {self.item_type}'
        if self.multi:
            instances_names = self._get_instances_names(instances)
            return get_list_as_string(instances_names)
        elif type(instances) in (list, tuple):
            return str(instances[0])
        elif type(self.get_single_instance_from_instances(instances)) is float:
            return str(instances)
        else:
            for transform_type in PM_TRANSFORM_TYPES:
                if isinstance(instances, transform_type):
                    return str(instances)
            raise TypeError('Unable to determine type properly')

    @property
    def callback(self):
        return self._callback

    @property
    def _tooltip_widgets(self) -> list:
        return [_f for _f in (self._label, self.line) if _f]

    # ______         _      _  _
    # | ___ \       | |    | |(_)
    # | |_/ / _   _ | |__  | | _   ___
    # |  __/ | | | || '_ \ | || | / __|
    # | |    | |_| || |_) || || || (__
    # \_|     \__,_||_.__/ |_||_| \___|
    def set(self, instances):
        """Set single long_name data item and then run optional callback."""
        check_types(instances, self.item_type, 'instances')
        if self.multi and len(instances) != 1:
            raise SelectionError(f'Expected exactly one item for a non-multi '
                                 f'holder, got: {instances}.')
        self._update_display(instances)

    # ______        _                _
    # | ___ \      (_)              | |
    # | |_/ / _ __  _ __   __  __ _ | |_   ___
    # |  __/ | '__|| |\ \ / / / _` || __| / _ \
    # | |    | |   | | \ V / | (_| || |_ |  __/
    # \_|    |_|   |_|  \_/   \__,_| \__| \___|
    def _set_tool_tip(self, instances):
        """Set default tooltip."""
        for widget in self._tooltip_widgets:
            widget.setToolTip(self.get_tooltip_from_instances(instances))

    def _update_display(self, instances):
        """Display the text in the QlineEdit nd update tooltip"""
        self.line.setText(self.get_text_from_instances(instances))
        self._set_tool_tip(instances)
