from __future__ import annotations

"""Animation Ui Module."""
import pprint

from collections import OrderedDict

from qtpy.QtWidgets import (QComboBox, QVBoxLayout, QTabWidget, QWidget,
                            QGridLayout, QLabel, QSpinBox)

from smks_core.src.qt.widgets.maya_widget import MayaWidget
from smks_core.src.qt.widgets.buttons.smart_button import SmartButton


class AutomonkWidget(MayaWidget):
    """Automonk Dialog."""

    # Make this unique enough if using it to clear previous instance!
    ui_name = 'Automonk Dialog'

    #  __   __   __   __   ___  __  ___    ___  __
    # |__) |__) /  \ |__) |__  |__)  |  | |__  /__`
    # |    |  \ \__/ |    |___ |  \  |  | |___ .__/

    #  __   __        __  ___  __        __  ___  __   __
    # /  ` /  \ |\ | /__`  |  |__) |  | /  `  |  /  \ |__)
    # \__, \__/ | \| .__/  |  |  \ \__/ \__,  |  \__/ |  \
    def __init__(self):
        super().__init__()
        self.setLayout(QVBoxLayout())

        tab_widget = QTabWidget()
        self.layout().addWidget(tab_widget)

        settings = (BodyTemplateWidget,
                    EditBodyTemplateWidget,
                    BuildRigWidget)
        for new_tab in settings:
            tab_widget.addTab(new_tab(), new_tab.__name__)


class PresetComboBox(QComboBox):
    def __init__(self, parent=None):
        super().__init__(parent=parent)
        self.presets = (
            'Biped', 'Quadruped', 'Insect', 'Arachnid', 'From Scene')
        self.addItems(self.presets)


class BodyTemplateLimbSettingsWidget(QTabWidget):
    def __init__(self, parent=None):
        super(BodyTemplateLimbSettingsWidget, self).__init__(parent=parent)
        self.setTabPosition(self.TabPosition.West)
        # Settings

        settings = OrderedDict()

        settings = (
            [
                (
                    'core',
                    (
                        'root',
                        'pelvis',
                        'spine',
                        'tail',
                        'shoulders',
                        'neck',
                        'head'
                    ),
                ),
                (
                    'sub-head',
                    (
                        'eyebrow',
                        'eyebrows',
                        'eyes',
                        'eye',
                        'ear',
                        'ears',
                        'nose',
                        'noseCenter',
                        'teethHigh',
                        'teethHighCenter',
                        'tongue',
                        'teethLow',
                        'jaw',
                        'jawTweak'
                    ),
                ),
                (
                    'arm',
                    [
                        'clavicle',
                        'arm',
                        'hand',
                    ],
                ),
                (
                    'leg', (
                        'hip',
                        'leg',
                        'foot'
                        'toes',
                        'heel',
                        'rfIn',
                        'rfOut',
                    ),
                ),
            ],
        )
        pprint.pprint(settings)
        for part in ('metacarpal', 'finger'):
            for finger in ('Thumb', 'Index', 'Middle', 'Ring', 'Little'):
                settings['arm'].append('{}{}'.format(part, finger))

        # Qt
        # self.setColumnStretch(0, 0)

        row = 0
        for block, limbs in settings.items():
            block_widget = QWidget()
            self.addTab(block_widget, block)
            block_widget.setLayout(QVBoxLayout())
            grid_layout = QGridLayout()
            grid_layout.setColumnStretch(0, 1)
            # self.addWidget(QtWidgets.QLabel(block), row, 0)
            row += 1

            for limb in limbs:
                grid_layout.addWidget(QLabel(limb), row, 0)
                grid_layout.addWidget(QSpinBox(), row, 1)
                grid_layout.addWidget(QSpinBox(), row, 2)
                row += 1
            block_widget.layout().addLayout(grid_layout)
            block_widget.layout().addStretch()


class BodyTemplateWidget(QWidget):
    """Animation UI."""

    #  __   __   __   __   ___  __  ___    ___  __
    # |__) |__) /  \ |__) |__  |__)  |  | |__  /__`
    # |    |  \ \__/ |    |___ |  \  |  | |___ .__/

    #  __   __        __  ___  __        __  ___  __   __
    # /  ` /  \ |\ | /__`  |  |__) |  | /  `  |  /  \ |__)
    # \__, \__/ | \| .__/  |  |  \ \__/ \__,  |  \__/ |  \
    def __init__(self, parent=None):
        super(BodyTemplateWidget, self).__init__(parent=parent)
        self.setLayout(QVBoxLayout())

        preset_layout = QGridLayout()
        preset_layout.addWidget(QLabel('Preset'), 0, 0)
        preset_layout.addWidget(PresetComboBox(), 0, 1)
        # preset_layout.setColumnStretch(1, 1)

        self.layout().addLayout(preset_layout)
        self.layout().addWidget(BodyTemplateLimbSettingsWidget())
        self.layout().addWidget(SmartButton(self._create_body_template))
        self.layout().addStretch()

        # self.setMaximumHeight(800)

    @staticmethod
    def _create_body_template():
        print('Create Body Template')


class EditBodyTemplateWidget(QWidget):
    """Animation UI."""

    #  __   __   __   __   ___  __  ___    ___  __
    # |__) |__) /  \ |__) |__  |__)  |  | |__  /__`
    # |    |  \ \__/ |    |___ |  \  |  | |___ .__/

    #  __   __        __  ___  __        __  ___  __   __
    # /  ` /  \ |\ | /__`  |  |__) |  | /  `  |  /  \ |__)
    # \__, \__/ | \| .__/  |  |  \ \__/ \__,  |  \__/ |  \
    def __init__(self, parent=None):
        super().__init__(parent=parent)
        self.setLayout(QVBoxLayout())


class BuildRigWidget(QWidget):
    """Animation UI."""

    #  __   __   __   __   ___  __  ___    ___  __
    # |__) |__) /  \ |__) |__  |__)  |  | |__  /__`
    # |    |  \ \__/ |    |___ |  \  |  | |___ .__/

    #  __   __        __  ___  __        __  ___  __   __
    # /  ` /  \ |\ | /__`  |  |__) |  | /  `  |  /  \ |__)
    # \__, \__/ | \| .__/  |  |  \ \__/ \__,  |  \__/ |  \
    def __init__(self, parent=None):
        super().__init__(parent=parent)
        self.setLayout(QVBoxLayout())
