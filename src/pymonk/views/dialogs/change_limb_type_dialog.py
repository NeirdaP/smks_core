from qtpy.QtWidgets import (QDialog, QGridLayout, QLabel, QVBoxLayout,
                            QHBoxLayout, QSizePolicy)
from qtpy.QtCore import Qt, Signal

from smks_core.src.logging import LOGGER
from smks_core.src.pymonk.core.maya.builders.enums import Category
from smks_core.src.pymonk.views.blocks.limb_builders_widget import (
    LimbBuildersWidget)
from smks_core.src.pymonk.views.widgets.limb_type_combo_box import (
    LimbTypeComboBox)
from smks_core.src.qt.widgets.buttons.smart_button import SmartButton


class ChangeLimbTypeDialog(QDialog):
    build_type_changed = Signal(str)

    def __init__(self, limb_name: str, limb_color: str, build_type: str,
                 parent=None):
        super().__init__(parent=parent)

        self._build_type = None

        # PySide
        self.limb_type_combo_box = LimbTypeComboBox()
        self.limb_type_combo_box.type_changed.connect(
                self.build_type_changed.emit)

        main_layout = QVBoxLayout()
        # main_layout.setSizePolicy(QSizePolicy.Minimum, QSizePolicy.Expanding)

        self.setWindowTitle(f'Change {limb_name} type dialog')

        self.q_label = QLabel(limb_name)
        self.q_label.setAlignment(Qt.AlignCenter)
        self.q_label.setStyleSheet('QLabel {color: %r; font: bold}' %(
            limb_color))

        type_layout = QHBoxLayout()
        type_layout.addWidget(self.limb_type_combo_box)

        sections_layout = QGridLayout()

        label_row = 1
        list_widget_row = 2

        for col, section in enumerate(Category):
            q_label = QLabel(section.value)
            q_label.setAlignment(Qt.AlignCenter)
            q_label.setSizePolicy(QSizePolicy.Minimum, QSizePolicy.Fixed)
            sections_layout.addWidget(q_label, label_row, col)
            list_widget = LimbBuildersWidget(limb_name)
            sections_layout.addWidget(list_widget, list_widget_row, col)
            sections_layout.setColumnStretch(col, 0)
            if section is Category.GUIDE:
                self.guide_builders_widget = list_widget
            elif section is Category.POST_GUIDE:
                self.post_guide_builders_widget = list_widget
            elif section is Category.MOD:
                self.mod_builders_widget = list_widget
            elif section is Category.RIG:
                self.rig_builders_widget = list_widget
            elif section is Category.POST_RIG:
                self.post_rig_builders_widget = list_widget

        self.set_new_type_btn = SmartButton()

        main_layout.addWidget(self.q_label)
        main_layout.addLayout(type_layout)
        main_layout.addLayout(sections_layout)
        main_layout.addWidget(self.set_new_type_btn)

        self.setLayout(main_layout)

        index = self.limb_type_combo_box.items.index(build_type)
        self.limb_type_combo_box.setCurrentIndex(index)

        # LOGGER.info(f'guide_builders: {guide_builders}')
        # self.guide_builders_widget.set_builders(guide_builders)
        # self.mod_builders_widget.set_builders(mod_builders)
        # self.rig_builders_widget.set_builders(rig_builders)

        self.set_new_type_btn.clicked.connect(self.accept)

    def set_builders(self, conditional_guide_builders,
                     conditional_post_guide_builders,
                     conditional_mod_builders,
                     conditional_rig_builders,
                     conditional_post_rig_builders):
        LOGGER.info(f'conditional_guide_builders: '
                    f'{conditional_guide_builders}')
        LOGGER.info(f'conditional_post_guide_builders: '
                    f'{conditional_post_guide_builders}')
        LOGGER.info(f'conditional_mod_builders: {conditional_mod_builders}')
        LOGGER.info(f'conditional_rig_builders: {conditional_rig_builders}')
        LOGGER.info(f'conditional_post_rig_builders: '
                    f'{conditional_post_rig_builders}')
        self.guide_builders_widget.set_builders(conditional_guide_builders
                                                or [])
        self.post_guide_builders_widget.set_builders(
                conditional_post_guide_builders or [])
        self.mod_builders_widget.set_builders(conditional_mod_builders or [])
        self.rig_builders_widget.set_builders(conditional_rig_builders or [])
        self.post_rig_builders_widget.set_builders(
                conditional_post_rig_builders or [])
