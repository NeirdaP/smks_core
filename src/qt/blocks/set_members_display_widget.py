from qtpy.QtWidgets import (QGroupBox, QVBoxLayout, QWidget, QHBoxLayout,
                               QPushButton)

from smks_core.src.logging.singletons import LOGGER

from smks_core.src.maya.rigging.sets import (hide_shapes_from_set,
                                             show_shapes_from_set)


class SetMembersDisplayWidget(QGroupBox):
    def __init__(self, title='Shapes Display for set members', model=None,
                 parent=None):
        super().__init__(title, parent=parent)

        self.model = model

        self.setCheckable(True)
        self.clicked.connect(self._group_box_clicked)

        intermediate_layout = QVBoxLayout()
        self.setLayout(intermediate_layout)

        self.visibility_widget = QWidget()
        intermediate_layout.addWidget(self.visibility_widget)

        set_members_display_layout = QHBoxLayout()
        self.visibility_widget.setLayout(set_members_display_layout)
        # self.setLayout(set_members_display_layout)

        hide_shapes_from_set_button = QPushButton("Hide Shapes from Set")
        hide_shapes_from_set_button.clicked.connect(
            self._hide_shapes_from_set_button_clicked)
        # ---------------------------------------------------------------------
        show_shapes_from_set_button = QPushButton("Show Shapes from Set")
        show_shapes_from_set_button.clicked.connect(
            self._show_shapes_from_set_button_clicked)
        # ---------------------------------------------------------------------
        set_members_display_layout.addWidget(hide_shapes_from_set_button)
        set_members_display_layout.addWidget(show_shapes_from_set_button)

        self._initialize()

    # Private callbacks
    def _group_box_clicked(self):
        self.visibility_widget.setVisible(self.isChecked())

    def _initialize(self):
        self.setChecked(False)
        self._group_box_clicked()

    def _hide_shapes_from_set_button_clicked(self):
        logger = LOGGER.getLogger('_hide_shapes_from_set_button_clicked')
        logger.debug('start...')
        hide_shapes_from_set()

    def _show_shapes_from_set_button_clicked(self):
        logger = LOGGER.getLogger('_show_shapes_from_set_button_clicked')
        logger.debug('start...')
        show_shapes_from_set()
