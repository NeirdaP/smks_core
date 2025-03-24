from qtpy.QtWidgets import (QPushButton, QVBoxLayout, QGroupBox,
                            QHBoxLayout, QCheckBox, QLabel, QComboBox)
from qtpy.QtGui import QColor, QPalette

from smks_core.src.logging import LOGGER
from smks_core.src.maya.get_type_objects import get_items_of_type
from smks_core.src.maya.selection.pymel import select_items
from smks_core.src.qt.dialogs.maya_dialog import MayaDialog
from smks_core.src.qt.widgets.icons.smart_icon import SmartIcon

ITEM_TYPES = (('objectSet', 'out_objectSet.png'),
              ('nurbsCurve', 'out_nurbsCurve.png'),
              ('mesh', 'pickGeometryObj.png'), ('lattice', 'out_lattice.png'),
              ('locator', 'out_locator.png'), ('joint', 'out_joint.png'),)


class SelectionDialogModel():
    def __init__(self):
        self.selected_object_type = []
        self.found_items = []
        self.full_scene = False


class SelectionDialog(MayaDialog):
    # Make this unique enough if using it to clear previous instance!
    ui_name = 'Selection_Dialog'

    def __init__(self, model_instance):
        super().__init__()

        self.model = model_instance

        self.positive_palette = QPalette(QColor(0, 255, 0))
        self.null_palette = QPalette(QColor(88, 88, 88))

        layout = QVBoxLayout()

        # Group Box -----------------------------------------------------------
        filtering_group_box = QGroupBox('Filter by type')
        filtering_group_box_layout = QVBoxLayout()
        filtering_group_box.setLayout(filtering_group_box_layout)
        # ----------------------------------------------------------------------

        # CheckBox ------------------------------------------------------------
        check_box_layout = QHBoxLayout()

        scene_filtering_check_box = QCheckBox()
        scene_filtering_check_box.stateChanged.connect(
            self._scene_filtering_check_box_changed)

        check_box_label = QLabel('Allow Full Scene filtering')

        check_box_layout.addWidget(scene_filtering_check_box)
        check_box_layout.addWidget(check_box_label)
        # ----------------------------------------------------------------------

        # Combo Box -----------------------------------------------------------
        type_combo_box = QComboBox()
        for item_type, icon_name in ITEM_TYPES:
            type_combo_box.addItem(SmartIcon(icon_name), item_type)

        type_combo_box.activated[str].connect(
            self._type_combo_box_activated)
        # type_combo_box.activated.connect(self._combo_box_highlighted)
        # ----------------------------------------------------------------------

        # Button --------------------------------------------------------------
        self.select_found_items_button = QPushButton('Select Found Items')
        self.select_found_items_button.clicked.connect(
            self._select_found_items_button_clicked)
        self.select_found_items_button.setDisabled(True)
        # ----------------------------------------------------------------------

        filtering_group_box_layout.addLayout(check_box_layout)
        filtering_group_box_layout.addWidget(type_combo_box)
        filtering_group_box_layout.addWidget(self.select_found_items_button)

        layout.addWidget(filtering_group_box)

        self.setLayout(layout)

        self._initialize()

    # Private methods #########################################################
    def _initialize(self):
        amount = len(self.model.found_items)
        LOGGER.debug('amount: {}'.format(amount))
        self._update_select_found_items_button(amount)

    def _update_select_found_items_button(self, amount):
        if amount:
            plural = ''
            if amount > 1:
                plural = 's'
            self.select_found_items_button.setText(
                "Select '{}' found item{}".format(amount, plural))
            self.select_found_items_button.setDisabled(False)
            self.select_found_items_button.setPalette(self.positive_palette)
        else:
            self.select_found_items_button.setText('Nothing were found')
            self.select_found_items_button.setDisabled(True)
            self.select_found_items_button.setPalette(self.null_palette)

    # Callbacks ###############################################################
    def _type_combo_box_activated(self, item_type):
        self.model.selected_object_type = item_type
        LOGGER.debug(self.model.selected_object_type)

        self.model.found_items = get_items_of_type(
                self.model.selected_object_type, self.model.full_scene)
        LOGGER.info(f'self.model.found_items: {self.model.found_items}')
        amount = len(self.model.found_items)
        plural = ''
        if amount > 1:
            plural = 's'
        LOGGER.info(f"Found '{amount}' item{plural}.")
        self._update_select_found_items_button(amount)

    def _select_found_items_button_clicked(self):
        if not self.model.found_items:
            LOGGER.warning('No item has been found yet so there is nothing to '
                           'select!')
        else:
            LOGGER.info(
                'Selecting {} items...'.format(len(self.model.found_items)))
            for item in self.model.found_items:
                LOGGER.debug(f'item: {item}')
            select_items(items=self.model.found_items)

    def _scene_filtering_check_box_changed(self, state):
        LOGGER.debug('state: {}'.format(state))
        if state:
            LOGGER.info("Allowing full scene filtering when nothing's "
                        "selected")
            self.model.full_scene = True
        else:
            LOGGER.info("Prohibiting full scene filtering when nothing's "
                        "selected")
            self.model.full_scene = False
