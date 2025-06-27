from qtpy.QtCore import Qt
from qtpy.QtWidgets import (QWidget, QLabel, QVBoxLayout, QGroupBox,
                               QGridLayout)

from smks_core.src.logging.singletons import LOGGER
from smks_core.src.qt.widgets.buttons.round_buttons import RoundButton


class LimbEditor(QWidget):
    """LimbEditor Class."""

    def __init__(self, parent=None):
        super().__init__(parent=parent)

        self._controller = None
        self.attribute_dict = {}

        # Controls ------------------------------------------------------------
        self.setLayout(QVBoxLayout())
        self.layout().setContentsMargins(0, 0, 0, 0)

        # Selected node's parent ----------------------------------------------
        parent_group = QGroupBox('Parent')
        parent_layout = QVBoxLayout()

        self.selected_node_parent_btn = RoundButton(self._select_parent)
        self.selected_node_parent_btn.setFlat(True)
        parent_layout.addWidget(self.selected_node_parent_btn)
        parent_group.setLayout(parent_layout)

        # Selected Node -------------------------------------------------------
        self.last_selected_node_btn = RoundButton(self._fit_last_selected)
        self.last_selected_node_btn.setFlat(True)

        last_limb_group = QGroupBox('Last selected limb')
        last_limb_group.setLayout(QVBoxLayout())
        last_limb_group.layout().addWidget(self.last_selected_node_btn)

        self.limb_info_layout = QGridLayout()
        self.limb_info_layout.setColumnStretch(1, 1)
        last_limb_group.layout().addLayout(self.limb_info_layout)

        self.layout().addWidget(parent_group)
        self.layout().addWidget(last_limb_group)
        self.layout().addStretch()
        # Dev Layout
        # layout.addWidget(dev_panel.DevPanel(self.controller))

    @property
    def controller(self):
        return self._controller

    def set_controller(self, controller):
        self._controller = controller

        for row, label in enumerate(
                self.controller.limb_graph_info_attributes):
            label = QLabel('')
            label.setAlignment(Qt.AlignCenter)
            self.limb_info_layout.addWidget(QLabel(label), row, 0)
            self.limb_info_layout.addWidget(label, row, 1)
            self.attribute_dict[label] = label

    # QPushButton clicked callbacks -------------------------------------------
    def _update_last_selected_btn(self):
        """Update text and color of the last selected limb button."""
        LOGGER.info('Updating last selected btn...')
        color = self.controller.last_selected_limb_color
        name = self.controller.last_selected_limb_name
        LOGGER.info('color: {}'.format(color))
        LOGGER.info('name: {}'.format(name))

        self.last_selected_node_btn.bg_color = color
        self.last_selected_node_btn.tx_color = Qt.black
        self.last_selected_node_btn.setText(name)

    def _update_selected_node_parent_btn(self):
        """Update text and color of the last selected limb button."""
        LOGGER.info('Updating selected node parent btn...')
        color = ''
        name = ''
        if self.controller.last_selected_limb_parent:
            color = self.controller.last_selected_limb_color
            name = self.controller.last_selected_limb_name
            LOGGER.info('color: {}'.format(color))
            LOGGER.info('name: {}'.format(name))

            LOGGER.debug("Querying parent '{}' color...".format(parent))
            # color = self.controller.get_limb_color(parent)
            color = parent.color.get()
            # name = self.controller.get_limb_name(parent)
            name = parent.nodeName().capitalize()
        self.selected_node_parent_btn.bg_color = color
        self.selected_node_parent_btn.tx_color = Qt.black
        self.selected_node_parent_btn.setText(name)

    def _update_limb_attributes(self):
        LOGGER.info('Updating limb attributes...')
        # for attribute, label in self.attribute_dict.items():
        #     text = str(last_dict.get(attribute, None))
        #     label.setText(text)
        #     color = QtGui.QColor(*self.controller.COLOR_DICT.get('green'))
        #     if text == 'None':
        #         color = QtGui.QColor(*self.controller.COLOR_DICT.get('orange'))
        #     palette = QtGui.QPalette()
        #     palette.setColor(QtGui.QPalette.WindowText, color)
        #     label.setPalette(palette)

    def update(self):
        if self.controller.last_selected_limb:
            self._update_last_selected_btn()
            self._update_selected_node_parent_btn()
            self._update_limb_attributes()

    def _select_parent(self):
        raise NotImplementedError('Yet to be implemented.')

    def _fit_last_selected(self):
        raise NotImplementedError('Yet to be implemented.')
