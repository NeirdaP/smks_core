"""Combo Menu Layouts."""
from qtpy.QtGui import QIcon
from qtpy.QtCore import Qt, Signal
from qtpy.QtWidgets import (QVBoxLayout, QHBoxLayout, QMenuBar, QLabel,
                            QLineEdit, QAction)

from smks_core.src.logging import LOGGER, get_
from smks_core.src.python.object_types import check_type

from smks_core.src.qt.widgets.buttons.icon_button import IconWidget
from smks_core.src.qt.widgets.icons.smart_icon import SmartIcon


class ComboMenuLayout(QVBoxLayout):
    index_changed = Signal(int)
    text_changed = Signal(str)
    value_changed = Signal()

    _menu_name = None
    _tooltip = None

    def __init__(self, label=False):
        super().__init__()
        self.setSpacing(0)
        menu_layout = QHBoxLayout()
        menu_bar = QMenuBar()

        self.menu = menu_bar.addMenu(self.menu_name)
        if self.tooltip:
            menu_bar.setToolTip(self.tooltip)
        self.menu.triggered.connect(self._handle_menu_triggered)
        menu_layout.addStretch()
        menu_layout.addWidget(menu_bar)
        menu_layout.addStretch()

        label_layout = QHBoxLayout()

        self.use_label = False
        if self.use_label:
            self.icon_widget = QLabel()
            self.icon_widget.setAlignment(Qt.AlignCenter)
        else:
            self.icon_widget = IconWidget()
            self.icon_widget.isFlat()
        self.label = QLineEdit()
        self.label.setReadOnly(True)
        label_layout.addWidget(self.icon_widget)
        if label:
            label_layout.addWidget(self.label)
            label_layout.addStretch()

        self.addLayout(menu_layout)
        self.addLayout(label_layout)
        self.addStretch()

        self._disable_widgets = (self.menu, self.label, self.icon_widget)
        # self._index = 0  # Deprecated

    # region Properties
    @property
    def menu_name(self) -> str:
        if not self._menu_name:
            raise NotImplementedError(f'Please define a _menu_name for '
                                      f'{self.__class__.__name__}')
        return self._menu_name

    @property
    def tooltip(self) -> str:
        if not self._tooltip:
            raise NotImplementedError(f'Please define a _tooltip for '
                                      f'{self.__class__.__name__}')
        return self._tooltip
    # endregion

    # region Static Methods
    @staticmethod
    def get_icon(item: str):
        check_type(item, str, 'item')
        icon_name = item
        return SmartIcon(icon_name)
    # endregion

    # region Public Methods
    def initialize(self, index=None):
        if not self._items:
            return None
        index = 0 if index is None else index
        LOGGER.debug(f'Initializing {__name__}...')

        value = self.get()
        LOGGER.debug(f'{get_(2)}Returning value: {value}')
        return value

    def set_index(self, index: int):
        check_type(index, int , 'index')
        LOGGER.debug(f'{get_(1)}Setting current index to: {index}')
        self._handle_menu_triggered(self.menu.actions()[index])

    def set_items(self):
        for item in [str(_) for _ in self._items]:
            self.menu.addAction(self.get_icon(item), item)

    def set_widgets_enabled(self, state):
        for widget in self._disable_widgets:
            widget.setEnabled(state)
    # endregion

    # region Private Methods
    def _add_none_choice(self):
        """Insert a None option in the menu actions."""
        self._typed_items.insert(0, None)  # add None type first
        self._items.insert(0, 'none')  # add none label first

    def _handle_menu_triggered(self, q_action: QAction):
        """
        Sets all at once the index, label and label icon based on
        passed parameter q_action.
        When subclassing, please make sure to execute _run_external_callbacks
        method after running this inherited method.
        Args:
            q_action: q_action passed as a connected signal
        """
        index = self.menu.actions().index(q_action)
        text = q_action.text()
        self._set_tooltip(text)
        self._set_icon(q_action.icon())
        self.index_changed.emit(index)  # emit menu index
        self.text_changed.emit(text)
        self.value_changed.emit(self._typed_items[index])  # emit menu value

    def _set_tooltip(self, text: str):
        self.label.setText(text)
        self.icon_widget.setToolTip(text)

    def _set_icon(self, icon: QIcon):
        if self.use_label:
            self.icon_widget.setPixmap(icon.pixmap(24, 24))
        else:
            self.icon_widget.setIcon(icon)
    # endregion
