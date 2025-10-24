from qtpy.QtWidgets import (QWidget, QGridLayout, QLabel, QComboBox,
                               QLineEdit)

from smks_core.src.smks_utils.logging.constants import SPACE
from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.qt.widgets.icons.smart_icon import SmartIcon

ITEM_TYPES = ('locator', 'joint', 'transform')
TYPE_SUFFIXES = {'locator': 'loc',
                 'joint': 'skin',
                 'transform': ''}


class ItemTypeWidget(QWidget):
    def __init__(self, model=None, parent=None):

        super().__init__(parent=parent)

        # Attributes
        self.model = model
        self.events = {
            event: dict() for event in ['Item Type Changed', ]}

        # Logger
        logger = LOGGER.getLogger('ItemTypeUi')
        logger.setLevel(LOGGER.INFO)

        # Qt Items
        layout = QGridLayout()
        layout.setColumnMinimumWidth(1, 180)

        item_type_label = QLabel('Item Type')
        base_name_label = QLabel('base_name')
        suffix_label = QLabel('suffix')

        self.item_type_combo_box = QComboBox()
        i = 0
        for item_type in ITEM_TYPES:
            logger.debug('{}item_type: {}'.format(SPACE, item_type))

            # icon_path = ressources_manager.get_icon_path(item_type)
            # logger.debug('{}icon_path: {}'.format(SPACE * 2, icon_path))
            #
            # pixmap = QtGui.QPixmap(icon_path)
            # icon = QtGui.QIcon(pixmap)
            icon = SmartIcon(item_type)
            self.item_type_combo_box.addItem(icon, item_type)
            i += 1
        self.item_type_combo_box.currentIndexChanged[str].connect(
            self._item_type_changed)

        self._base_name_line = QLineEdit()
        self._base_name_line.textChanged.connect(
            self._base_name_line_text_changed)

        self._suffix_line = QLineEdit()
        self._suffix_line.textChanged.connect(
            self._suffix_line_text_changed)

        layout.addWidget(item_type_label, 0, 0)
        layout.addWidget(base_name_label, 0, 1)
        layout.addWidget(suffix_label, 0, 2)
        layout.addWidget(self.item_type_combo_box, 1, 0)
        layout.addWidget(self._base_name_line, 1, 1)
        layout.addWidget(self._suffix_line, 1, 2)

        self.setLayout(layout)

        self.initialize()

    # Private Methods
    def _base_name_line_text_changed(self, text):
        logger = LOGGER.getLogger('_base_name_line_text_changed')
        logger.setLevel(LOGGER.INFO)
        self.controller.base_name = text
        logger.debug("base_name is now: '{}'".format(self.controller.base_name))

    def _suffix_line_text_changed(self, text):
        logger = LOGGER.getLogger('_suffix_line_text_changed')
        logger.setLevel(LOGGER.INFO)
        self.controller.suffix = text
        logger.debug("suffix is now: '{}'".format(self.controller.suffix))

    def _update_base_name_line(self):
        self._base_name_line.setText(self.controller.base_name)

    def _update_suffix_from_type(self):
        self.controller.suffix = TYPE_SUFFIXES.get(self.controller.transform_type, '')
        self._suffix_line.setText(self.controller.suffix)

    def _update_item_type_combo_box(self):
        type_index = ITEM_TYPES.index(self.controller.transform_type)
        self.item_type_combo_box.setCurrentIndex(type_index)

    def _item_type_changed(self, text):
        logger = LOGGER.getLogger('_item_type_changed')
        logger.setLevel(LOGGER.INFO)
        self.controller.transform_type = text
        logger.debug("item type is now: '{}'".format(self.controller.transform_type))
        self._update_suffix_from_type()
        self.dispatch('Item Type Changed', '')

    def initialize(self):
        self._update_base_name_line()
        self._update_suffix_from_type()
        self._update_item_type_combo_box()
        self.dispatch('Item Type Changed', '')

    def get_subscribers(self, event):
        return self.events[event]

    def register(self, event, who, callback=None):
        logger = LOGGER.getLogger('register')
        logger.setLevel(LOGGER.INFO)

        logger.debug(
            'registering object {} as a subscriber for event {} with callback'
            ' {}'.format(who, event, callback))
        if callback is None:
            callback = getattr(who, 'update')
        self.get_subscribers(event)[who] = callback

    def unregister(self, event, who):
        del self.get_subscribers(event)[who]

    def dispatch(self, event, message):
        logger = LOGGER.getLogger('dispatch')
        logger.setLevel(LOGGER.INFO)

        for subscriber, callback in list(self.get_subscribers(event).items()):
            logger.debug('event: {}'.format(event))
            logger.debug('subscriber: {}'.format(subscriber))
            logger.debug('callback: {}'.format(callback))
            callback()
