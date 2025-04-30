from qtpy.QtWidgets import QGroupBox, QGridLayout, QWidget, QVBoxLayout
from qtpy.QtCore import Qt, Signal

from smks_core.src.qt.widgets.buttons.smart_button import SmartButton
from smks_core.src.pymonk.views.blocks._abstract_buttons_widget import AbstractButtonsWidget
from smks_core.src.qt.widgets.icons.smart_icon import SmartIcon


class ButtonsWidget(AbstractButtonsWidget):
    """Edit Panel Class."""
    
    print_asset_clicked = Signal()
    export_asset_structure_clicked = Signal()
    import_asset_structure_clicked = Signal()

    export_guides_matrix_clicked = Signal()
    import_guides_matrix_clicked = Signal()

    export_guide_joints_shape_clicked = Signal()
    import_guide_joints_shape_clicked = Signal()

    export_anims_shape_clicked = Signal()
    import_anims_shape_clicked = Signal()

    mass_export_skin_clicked = Signal()
    mass_import_skin_clicked = Signal()

    def __init__(self):
        super().__init__()

        grid_layout = QGridLayout()

        select_icn = SmartIcon('select')

        self.print_asset_structure_btn = SmartButton(self.print_icn)
        self.print_asset_structure_btn.clicked.connect(
                self.print_asset_clicked)
        self.print_selected_limbs_btn = SmartButton(select_icn)


        # Asset Structure
        self.export_asset_structure_btn = SmartButton(self.export_icn)
        self.export_asset_structure_btn.clicked.connect(
                self.export_asset_structure_clicked)

        self.import_asset_structure_btn = SmartButton(self.import_icn)
        self.import_asset_structure_btn.clicked.connect(
                self.import_asset_structure_clicked)

        self.export_guides_matrix_btn = SmartButton(self.export_icn)
        self.export_guides_matrix_btn.clicked.connect(
                self.export_guides_matrix_clicked)

        self.import_guides_matrix_btn = SmartButton(self.import_icn)
        self.import_guides_matrix_btn.clicked.connect(
                self.import_guides_matrix_clicked)

        self.export_guide_joints_shape_btn = SmartButton(self.export_icn)
        self.export_guide_joints_shape_btn.clicked.connect(
                self.export_guide_joints_shape_clicked)

        self.import_guide_joints_shape_btn = SmartButton(self.import_icn)
        self.import_guide_joints_shape_btn.clicked.connect(
                self.import_guide_joints_shape_clicked)

        self.export_anims_shape_btn = SmartButton(self.export_icn)
        self.export_anims_shape_btn.clicked.connect(
                self.export_anims_shape_clicked)

        self.import_anims_shape_btn = SmartButton(self.import_icn)
        self.import_anims_shape_btn.clicked.connect(
                self.import_anims_shape_clicked)


        self.mass_export_skin_button = SmartButton(self.export_icn)
        self.mass_export_skin_button.clicked.connect(
                self.mass_export_skin_clicked)

        self.mass_import_skin_button = SmartButton(self.import_icn)
        self.mass_import_skin_button.clicked.connect(
                self.mass_import_skin_clicked)

        # display_mode_layout = QHBoxLayout()
        # display_mode_layout.setContentsMargins(0, 0, 0, 0)
        # display_mode_layout.addWidget(self.limbs_mode_btn)
        # display_mode_layout.addWidget(self.guides_mode_btn)
        # display_mode_layout.addWidget(self.anim_mode_btn)

        settings = (('Limbs', (self.export_asset_structure_btn,
                               self.import_asset_structure_btn)),
                    ('Guides', (self.export_guides_matrix_btn,
                                self.import_guides_matrix_btn)),
                    ('Guide Shapes', (self.export_guide_joints_shape_btn,
                                      self.import_guide_joints_shape_btn)),
                    ('Anims Shape', (self.export_anims_shape_btn,
                                     self.import_anims_shape_btn)),
                    ('Skin Weights', (self.mass_export_skin_button,
                                      self.mass_import_skin_button)))
        for column, (group_label, buttons) in enumerate(settings):
            widget = QWidget(parent=self)
            section_layout = QVBoxLayout()
            section_layout.setContentsMargins(0, 0, 0, 0)

            widget.setLayout(section_layout)
            group = QGroupBox(group_label, parent=self)
            group.setAlignment(Qt.AlignCenter)
            section_layout.addWidget(group)
            group_layout = QVBoxLayout()
            group_layout.setContentsMargins(0, 0, 0 ,0)
            group.setLayout(group_layout)
            for button in buttons:
                group_layout.addWidget(button)
            grid_layout.addWidget(widget, 0, column)

        # self.layout().addLayout(display_mode_layout)
        self.layout().addLayout(grid_layout)
