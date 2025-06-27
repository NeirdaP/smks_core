from qtpy import QtWidgets, QtCore
from smks_core.src.logging.singletons import LOGGER
from smks_core.src.qt.widgets.icons.smart_icon import SmartIcon


class SelectListDialog(QtWidgets.QDialog):
    """
    Class of a QDialog with builtin widget and methods to display a filterable
    list of items in a QListWidget, with a QPushButton connectable to a
    controller.
    """
    def __init__(self, items, *args, **kwargs):
        super(SelectListDialog, self).__init__(*args, **kwargs)
        self._controller = None
        self._items = items

        self.setLayout(QtWidgets.QVBoxLayout())

        # search bar to help looking for a specific limb through filter
        self.search_bar = QtWidgets.QLineEdit()
        self.search_bar.textChanged.connect(self._update_list_widget)

        # List widget to display choices in a vertical way
        self.items_list_widget = QtWidgets.QListWidget()
        self.items_list_widget.setIconSize(QtCore.QSize(256, 256))
        self.items_list_widget.setSizeAdjustPolicy(
            QtWidgets.QAbstractScrollArea.AdjustToContents)
        self.items_list_widget.setSizePolicy(
            QtWidgets.QSizePolicy.MinimumExpanding,
            QtWidgets.QSizePolicy.MinimumExpanding)
        for item in self.items:
            self._add_item(item)
        # self.items_list_widget.addItems(self.items)
        self.items_list_widget.doubleClicked.connect(self._validate_choice)

        # choice validation button
        # self.button = sw.SmartButton(self._validate_choice)

        self.layout().addWidget(self.search_bar)
        self.layout().addWidget(self.items_list_widget)
        # self.layout().addWidget(self.button)

    @property
    def items(self):
        return self._items

    def showEvent(self, arg__1):
        super(SelectListDialog, self).showEvent(arg__1)
        self.items_list_widget.adjustSize()
        self.adjustSize()

    def _add_item(self, item_name):
        q_item = QtWidgets.QListWidgetItem(SmartIcon(item_name), item_name)
        self.items_list_widget.addItem(q_item)

    def _validate_choice(self, index):
        """
        :return: index of the selected item among self.items (independent of
        filtering)
        :rtype: int
        """
        LOGGER.info('self.items: {}'.format(self.items))
        current_item = self.items_list_widget.currentItem()
        LOGGER.info('current_item: {}'.format(current_item))

        index = self.items_list_widget.currentItem().text()
        LOGGER.info('index: {}'.format(index))
        result = self.items.index(index)
        LOGGER.info('result: {}'.format(result))
        result += 1
        LOGGER.info('result +1: {}'.format(result))
        self.done(result)

    def _update_list_widget(self, search):
        self.items_list_widget.clear()
        for item in self.items:
            if search in item:
                self._add_item(item)

    def set_controller(self, controller):
        self._controller = controller
        self.items_list_widget.currentTextChanged.connect(
            self.controller.set_selected_item)
