"""Animation Ui Module."""
from qtpy import QtWidgets

# Core - Models
from smks_core.src.models.extendable_model import ExtendableModel

# Core # Qt
from smks_core.src.qt.blocks.mass_constrain_widget import (
    MassConstrainWidget, MassConstrainUiModel)
from smks_core.src.qt.blocks.tangent_widget import TangentWidget
from smks_core.src.qt.blocks.time_offset_widget import (TimeOffsetWidget,
                                                        TimeOffsetUiModel)
from smks_core.src.qt.dialogs.maya_widget import MayaWidget
from smks_core.src.qt.widgets.icons.smart_icon import SmartIcon

# Core - Maya
from smks_core.src.maya.animation.utils import select_anim_curves
from smks_core.src.maya.create_items import create_snapped_locators
from smks_core.src.pymel.core.utils import (select_controllers,
                                            create_snapped_controller)


class AnimationUiModel(ExtendableModel):
    """Animation UI Model."""

    def __init__(self):
        """Constructor."""
        super().__init__()

        self.select_mode = 0
        self.allow_inter_frames = False
        self.old_frame = 1
        self.new_frame = 1


class AnimationUi(MayaWidget):
    """Animation UI."""

    # Make this unique enough if using it to clear previous instance!
    ui_name = 'Animation_Dialog'

    def __init__(self, model):
        """Constructor."""
        self.model = model
        self._update_model()

        super().__init__()

        # Qt
        self.setLayout(QtWidgets.QVBoxLayout())

        labels = ('Select', 'Create')
        settings = {'Select': (select_anim_curves, ),
                    'Create': (create_snapped_locators,
                               create_snapped_controller)}
        group_layouts = []
        for group_label in labels:
            callbacks = settings.get(group_label)
            group_box = QtWidgets.QGroupBox(group_label)
            group_layout = QtWidgets.QVBoxLayout()
            group_box.setLayout(group_layout)
            for callback in callbacks:
                name_parts = callback.__name__.split('_')
                nice_parts = [p.capitalize() for p in name_parts]
                nice_name = ' '.join(nice_parts)
                # icon_path = ressources_manager.get_icon_path(
                #     '_'.join(name_parts[-2:])[:-1])
                # pixmap = QtGui.QPixmap(icon_path)
                # icon = QtGui.QIcon(pixmap)
                SmartIcon('_'.join(name_parts[-2:])[:-1])
                button = QtWidgets.QPushButton(icon, nice_name)
                button.clicked.connect(callback)
                group_layout.addWidget(button)
            group_layouts.append(group_layout)
            self.layout().addWidget(group_box)

        select_layout, create_layout = group_layouts

        select_controllers_layout = QtWidgets.QHBoxLayout()

        select_controllers_combo_box = QtWidgets.QComboBox()
        self.select_modes = ['all', 'body', 'facial']
        select_controllers_combo_box.addItems(self.select_modes)
        select_controllers_combo_box.setMaximumWidth(50)
        select_controllers_combo_box.activated.connect(
                self._update_select_mode)

        select_controllers_btn = QtWidgets.QPushButton('Select controllers')
        select_controllers_btn.clicked.connect(self._select_controllers)

        for widget in (select_controllers_combo_box, select_controllers_btn):
            select_controllers_layout.addWidget(widget)

        select_layout.addLayout(select_controllers_layout)

        settings = (('Set', TangentWidget),
                    ('Constrain', MassConstrainWidget),
                    ('Time Offset', TimeOffsetWidget))
        for label, widget in settings:
            group_box = QtWidgets.QGroupBox(label)
            layout = QtWidgets.QVBoxLayout()
            layout.addWidget(widget(self.model))
            group_box.setLayout(layout)
            self.layout().addWidget(group_box)

        self.layout().addStretch()

    @property
    def select_mode(self):
        return self.model.select_mode

    @select_mode.setter
    def select_mode(self, index):
        self.model.select_mode = index

    def _update_model(self):
        # Model extend
        extra_models = (TimeOffsetUiModel(), MassConstrainUiModel())
        for extra_model in extra_models:
            self.model.extend_model(extra_model)

    def _update_select_mode(self, index):
        self.select_mode = index

    # Private methods #########################################################
    def _select_controllers(self):
        select_controllers(self.select_modes[self.select_mode])
