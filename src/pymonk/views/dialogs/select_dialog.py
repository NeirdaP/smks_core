from qtpy import QtWidgets
from smks_core.src.qt.widgets.icons.smart_icon import SmartIcon


class SelectDialog(QtWidgets.QDialog):
    def __init__(self, items, title='Select', *args, **kwargs):
        super(SelectDialog, self).__init__(*args, **kwargs)
        self._controller = None
        self._items = items
        self.setWindowTitle(title)
        self.setMinimumWidth(150)
        self.setLayout(QtWidgets.QVBoxLayout())
        self.layout().setContentsMargins(0, 0, 0, 0)
        self.layout().setSpacing(0)
        # search bar to help looking for a specific limb through filter
        self.search_bar = QtWidgets.QLineEdit()
        self.search_bar.textChanged.connect(self._update_list_widget)

        self.button_grp = QtWidgets.QButtonGroup(self)
        self.button_grp.buttonClicked.connect(self._validate_choice)
        self.add_items(self.items)

    @property
    def items(self):
        return self._items

    @property
    def controller(self):
        return self._controller

    @property
    def buttons(self):
        return self._buttons_dict.values()

    def clear_items(self):
        for button in self.buttons:
            self.removeWidget(button)

    def add_item(self, item):
        button = QtWidgets.QPushButton(SmartIcon(item), item)
        # button = SmartButton(label=item)
        print('adding item {} ({})...'.format(item, type(item)))
        print('button: {}'.format(button))
        self.button_grp.addButton(button)

    def add_items(self, items):
        for item in items:
            self.add_item(item)
        for _ in self.button_grp.buttons():
            self.layout().addWidget(_)

    def _validate_choice(self, button):
        index = self.button_grp.buttons().index(button)
        print('index: {}'.format(index))
        self.done(index + 1)

    def _update_list_widget(self, search):
        self.items_layout.clear_items()
        filtered_items = []
        for item in self.items:
            if search in item:
                filtered_items.append(item)
