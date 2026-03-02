"""Attribute Tools Ui Module."""

from smks_core.src.smks_utils.logging import LOGGER
from qtpy import QtWidgets

from smks_core.src.maya.core.nodes.attributes.utils import get_attr_variations
from smks_core.src.maya.selection.cmds import get_selection
from smks_core.src.qt.widgets.maya_widget import MayaWidget


class AttributeToolsMayaWidget(MayaWidget):
    """
    Attributes Ui Class.
    Possibly Deprecated (not used)
    """

    def __init__(self, parent=None):
        """Constructor."""
        super().__init__(parent=parent)

        self.item = None
        self.attr = None
        self.min_time = None
        self.max_time = None
        self.time_step = None

        layout = QtWidgets.QVBoxLayout()

        sub_layout = QtWidgets.QGridLayout()

        # Line Edits ##########################################################
        item_label = QtWidgets.QLabel('item')
        attr_label = QtWidgets.QLabel('attr')
        min_label = QtWidgets.QLabel('min')
        max_label = QtWidgets.QLabel('max')
        step_label = QtWidgets.QLabel('step')

        self.item_line = QtWidgets.QLineEdit()
        self.item_line.textChanged.connect(self._item_line_text_changed)
        attr_line = QtWidgets.QLineEdit()
        attr_line.textChanged.connect(self._attr_line_text_changed)
        min_line = QtWidgets.QLineEdit()
        min_line.textChanged.connect(self._min_line_text_changed)
        max_line = QtWidgets.QLineEdit()
        max_line.textChanged.connect(self._max_line_text_changed)
        step_line = QtWidgets.QLineEdit()
        step_line.textChanged.connect(self._step_line_text_changed)

        get_item_button = QtWidgets.QPushButton('Get Item')
        get_item_button.clicked.connect(
            self.get_item_button_clicked)

        sub_layout.addWidget(item_label, 0, 0)
        sub_layout.addWidget(attr_label, 1, 0)
        sub_layout.addWidget(min_label, 2, 0)
        sub_layout.addWidget(max_label, 3, 0)
        sub_layout.addWidget(step_label, 4, 0)

        sub_layout.addWidget(self.item_line, 0, 1)
        sub_layout.addWidget(attr_line, 1, 1)
        sub_layout.addWidget(min_line, 2, 1)
        sub_layout.addWidget(max_line, 3, 1)
        sub_layout.addWidget(step_line, 4, 1)

        sub_layout.addWidget(get_item_button, 0, 2)

        # Button ##############################################################
        get_variations_button = QtWidgets.QPushButton('Get Variations')
        get_variations_button.clicked.connect(
            self.get_variations_button_clicked)

        layout.addLayout(sub_layout)
        layout.addWidget(get_variations_button)
        layout.addStretch()

        self.setLayout(layout)

    def _item_line_text_changed(self, text):
        logger = LOGGER.getLogger('_item_line_text_changed')
        logger.setLevel(LOGGER.INFO)

        self.item = text
        logger.debug('self.item: {}'.format(self.item))

    def _attr_line_text_changed(self, text):
        logger = LOGGER.getLogger('_attr_line_text_changed')
        logger.setLevel(LOGGER.INFO)

        self.attr = text
        logger.debug('self.attr: {}'.format(self.attr))

    def _min_line_text_changed(self, text):
        logger = LOGGER.getLogger('_min_line_text_changed')
        logger.setLevel(LOGGER.INFO)

        self.min_time = float(text)
        logger.debug('self.min_time: {}'.format(self.min_time))

    def _max_line_text_changed(self, text):
        logger = LOGGER.getLogger('_max_line_text_changed')
        logger.setLevel(LOGGER.INFO)

        self.max_time = float(text)
        logger.debug('self.max_time: {}'.format(self.max_time))

    def _step_line_text_changed(self, text):
        logger = LOGGER.getLogger('_step_line_text_changed')
        logger.setLevel(LOGGER.INFO)

        self.time_step = float(text)
        logger.debug('self.time_step: {}'.format(self.time_step))

    def get_item_button_clicked(self):
        selected_items = get_selection()
        self.item_line.setText(selected_items[0])

    def get_variations_button_clicked(self):
        logger = LOGGER.getLogger('get_variations_button_clicked')
        logger.setLevel(LOGGER.INFO)

        attr_variations = get_attr_variations(
            item=self.item,
            attr=self.attr,
            time_range=[self.min_time, self.max_time],
            time_step=self.time_step)
        logger.debug(attr_variations)
