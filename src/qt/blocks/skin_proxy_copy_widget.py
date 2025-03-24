"""Skin Tools Module."""
from functools import partial

from qtpy.QtWidgets import (QWidget, QLabel, QVBoxLayout, QGridLayout,
                            QPushButton, QScrollArea, QLineEdit)

from smks_core.src.maya.selection.pymel import select_items
from smks_core.src.qt.widgets.buttons.smart_button import SmartButton
from smks_core.src.qt.widgets.icons.smart_icon import SmartIcon


class SkinProxyCopyWidget(QWidget):
    """Copy Skin Weights from any Skin proxy geometry found in the scene
    onto selected geometries."""

    ui_name = 'SkinTools'
    icon_name = 'skin_proxy'

    def __init__(self, parent=None):
        """Constructor."""
        super().__init__(parent=parent)
        self._controller = None
        self.select_icon = SmartIcon('select', color='yellow')
        self.proxy_buttons = set()

        self.setLayout(QVBoxLayout())

        header_layout = QGridLayout()
        refresh_button = SmartButton(self._refresh_proxy_buttons, label=0,
                                     icon=SmartIcon('refresh'))
        header_layout.addWidget(QLabel('Geometries with suffix: '),
                                0, 0)
        self.suffix_line_edit = QLineEdit('suffix')
        # self.suffix_line_edit.setReadOnly(True)
        self.suffix_line_edit.setDisabled(True)
        header_layout.addWidget(self.suffix_line_edit, 0, 1)
        header_layout.addWidget(QWidget(), 0, 2)
        header_layout.addWidget(refresh_button, 0, 3)
        header_layout.setColumnStretch(0, 0)
        header_layout.setColumnStretch(1, 0)
        header_layout.setColumnStretch(2, 1)
        header_layout.setColumnStretch(3, 0)

        proxies_widget = QWidget()
        self.proxies_layout = QVBoxLayout()
        proxies_widget.setLayout(self.proxies_layout)

        # Create a scroll area
        scroll_area = QScrollArea(self)
        scroll_area.setWidgetResizable(True)

        # Set the layout of the scroll area
        scroll_area.setWidget(proxies_widget)

        self.layout().addLayout(header_layout)
        self.layout().addWidget(scroll_area)


    @property
    def controller(self):
        return self._controller

    @staticmethod
    def _get_skin_as_button(controller, proxy):
        proxy_name = proxy.shortName()
        if proxy_name.endswith('_skin_proxy_geo'):
            nice_name = proxy_name[:-15]
        else:
            nice_name = proxy_name
        button = QPushButton(f'Skin as {nice_name}')
        button.setToolTip(f'Copy skin weights from {proxy_name} onto '
                          f'selected items.')
        # callback = lambda p=proxy: controller.copy_skin_from_proxy(p)
        callback = partial(controller.copy_skin_from_proxy, proxy)
        button.clicked.connect(callback)

        return button

    def _get_select_button(self, controller, proxy):
        button = SmartButton()
        button.setToolTip(f'Select {proxy}.')

        callback = partial(select_items, (proxy,))
        button.clicked.connect(callback)
        button.setIcon(self.select_icon)
        return button

    def _get_proxy_layout(self, controller, proxy):
        """

        Args:
            controller:
            proxy (pm.nt.Transform):

        Returns (QLayout):

        """
        layout = QGridLayout()
        skin_as_button = self._get_skin_as_button(controller, proxy)
        select_button = self._get_select_button(controller, proxy)
        layout.setColumnStretch(0, 1)
        layout.setColumnStretch(1, 0)
        layout.addWidget(skin_as_button, 0, 0)
        layout.addWidget(select_button, 0, 1)
        self.proxy_buttons.add(select_button)
        return layout

    @classmethod
    def delete_layout_and_widgets(cls, layout):
        if layout is not None:
            while layout.count():
                item = layout.takeAt(0)
                widget = item.widget()
                sub_layout = item.layout()

                if widget:
                    widget.deleteLater()
                elif sub_layout:
                    cls.delete_layout_and_widgets(sub_layout)

    def _clear_buttons(self):
        self.delete_layout_and_widgets(self.proxies_layout)

    def _refresh_proxy_buttons(self):
        """
        Refresh the proxy buttons based on skin proxy geometries found from
        the scene.
        """
        self._clear_buttons()
        controller = self.controller
        layout = self.proxies_layout
        skin_proxies = controller.get_skin_proxy_items()
        for proxy in skin_proxies:
            proxy_layout = self._get_proxy_layout(controller, proxy)
            layout.addLayout(proxy_layout)
        layout.addStretch()

    def set_controller(self, controller):
        """
        Set self._controller with given controller and transmit it to any
        attribute that requires it to function.
        Args:
            controller: controller instance

        Returns:

        """
        self._controller = controller
        self.suffix_line_edit.setText(controller.skin_proxy_suffix)
        self._refresh_proxy_buttons()

