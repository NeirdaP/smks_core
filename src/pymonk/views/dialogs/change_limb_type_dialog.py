from qtpy.QtWidgets import (QDialog, QGridLayout, QLabel, QVBoxLayout,
                            QHBoxLayout, QSizePolicy)
from qtpy.QtCore import Qt

from smks_core.src.logging import LOGGER
from smks_core.src.pymonk.core.limbs.settings.limb_settings import LimbSettings
from smks_core.src.pymonk.core.limbs.settings.tools import (
    get_default_limb_settings)
from smks_core.src.pymonk.core.maya.builders.enums import Category
from smks_core.src.pymonk.views.blocks.limb_builders_widget import LimbBuildersWidget
from smks_core.src.pymonk.views.widgets.limb_type_combo_box import LimbTypeComboBox
from smks_core.src.qt.widgets.buttons.smart_button import SmartButton


class ChangeLimbTypeDialog(QDialog):

    def __init__(self, limb_name: str, limb_color: str, build_type: str,
                 limb_label: str, parent=None):
        super().__init__(parent=parent)

        self._controller = None
        self._build_type = None
        self._limb_label = limb_label

        # PySide
        self.limb_type_combo_box = LimbTypeComboBox()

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
        self.set_type(build_type)

        # LOGGER.info(f'guide_builders: {guide_builders}')
        # self.guide_builders_widget.set_builders(guide_builders)
        # self.mod_builders_widget.set_builders(mod_builders)
        # self.rig_builders_widget.set_builders(rig_builders)

    @property
    def controller(self):
        return self._controller

    @property
    def model(self):
        return self.controller.model

    @property
    def build_type(self):
        return self._build_type

    @property
    def limb_label(self):
        return self._limb_label

    def set_type(self, build_type):
        LOGGER.info(f'Setting type: {build_type}...')
        self._build_type = build_type
        limb_settings = get_default_limb_settings(build_type,
                                                  limb_label=self.limb_label)
        LOGGER.info(f'limb_settings: {limb_settings}...')
        self._set_builders_from_limb_settings(limb_settings)

    def set_controller(self, ctrl):
        self._controller = ctrl
        self.limb_type_combo_box.currentTextChanged.connect(self.set_type)
        self.set_new_type_btn.subscribe(self.accept)

    def _set_builders_from_limb_settings(self, limb_settings: LimbSettings):
        self.guide_builders_widget.set_builders(
                limb_settings.conditional_guide_builders)
        self.post_guide_builders_widget.set_builders(
                limb_settings.conditional_post_guide_builders)
        self.mod_builders_widget.set_builders(
                limb_settings.conditional_mod_builders)
        self.rig_builders_widget.set_builders(
                limb_settings.conditional_rig_builders)
        self.post_rig_builders_widget.set_builders(
                limb_settings.conditional_post_rig_builders)
