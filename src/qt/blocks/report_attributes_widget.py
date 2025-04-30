from qtpy.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QCheckBox

from smks_core.src.maya.nodes.deformers.tools import report_deformer_attributes
from smks_core.src.models.extendable_model import ExtendableModel
from smks_core.src.qt.blocks.item_input_widget import ItemInputWidget
from smks_core.src.qt.widgets.buttons.smart_button import SmartButton
from smks_core.src.qt.widgets.icons.smart_icon import SmartIcon


class ReportAttributesWidgetModel(ExtendableModel):
    def __init__(self):
        super().__init__()
        self.deformer = ''
        self.dest_item = ''


class ReportAttributesWidget(QWidget):
    """Report Attributes Widget."""
    def __init__(self, model, *args, **kwargs):
        """Constructor."""
        super().__init__(*args, **kwargs)
        self._controller = None  # TODO - Remove
        self._model = model

        self.model.extend_model(ReportAttributesWidgetModel())

        self.setLayout(QVBoxLayout())

        sub_layout = QHBoxLayout()
        self.deformer_holder = ItemInputWidget(icon='export',
                                               transform_type='non_linear_handles',
                                               multi=False)
        self.dest_item_holder = ItemInputWidget(label=' -> ', icon='import',
                                                transform_type='transforms')
        sub_layout.addWidget(self.deformer_holder)
        sub_layout.addWidget(self.dest_item_holder)

        self.explicit_name_box = QCheckBox('Use Explicit Long Name')
        self.explicit_name_box.setChecked(True)

        self.report_deformer_attributes_btn = SmartButton(icon=SmartIcon(
            'deformer'))
        self._report_blendshape_attributes_btn = SmartButton(icon=SmartIcon(
            'blendshape'))

        self.layout().addLayout(sub_layout)
        self.layout().addWidget(self.explicit_name_box)
        self.layout().addWidget(self.report_deformer_attributes_btn)
        self.layout().addWidget(self._report_blendshape_attributes_btn)

#  ____                            _   _
# |  _ \ _ __ ___  _ __   ___ _ __| |_(_) ___  ___
# | |_) | '__/ _ \| '_ \ / _ \ '__| __| |/ _ \/ __|
# |  __/| | | (_) | |_) |  __/ |  | |_| |  __/\__ \
# |_|   |_|  \___/| .__/ \___|_|   \__|_|\___||___/
#                 |_|
    @property
    def controller(self):
        return self._controller

    @property
    def model(self):
        return self._model

    @property
    def use_explicit_long_names(self):
        return self.explicit_name_box.isChecked()

    @property
    def deformer(self):
        return self.deformer_holder.get()

    @property
    def dest_item(self):
        return self.dest_item_holder.get()

#  ____       _            _         __  __      _   _               _
# |  _ \ _ __(_)_   ____ _| |_ ___  |  \/  | ___| |_| |__   ___   __| |___
# | |_) | '__| \ \ / / _` | __/ _ \ | |\/| |/ _ \ __| '_ \ / _ \ / _` / __|
# |  __/| |  | |\ V / (_| | ||  __/ | |  | |  __/ |_| | | | (_) | (_| \__ \
# |_|   |_|  |_| \_/ \__,_|\__\___| |_|  |_|\___|\__|_| |_|\___/ \__,_|___/


#  ____        _   _                 ____      _ _ _                _
# | __ ) _   _| |_| |_ ___  _ __    / ___|__ _| | | |__   __ _  ___| | _____
# |  _ \| | | | __| __/ _ \| '_ \  | |   / _` | | | '_ \ / _` |/ __| |/ / __|
# | |_) | |_| | |_| || (_) | | | | | |__| (_| | | | |_) | (_| | (__|   <\__ \
# |____/ \__,_|\__|\__\___/|_| |_|  \____\__,_|_|_|_.__/ \__,_|\___|_|\_\___/

    def set_controller(self, controller):
        """
        TODO - Use Signals instead of set_controller method
        Args:
            controller:

        Returns:

        """
        self._controller = controller

        self.deformer_holder.set(self.model.deformer)
        self.dest_item_holder.set(self.model.dest_item)
        self.report_deformer_attributes_btn.subscribe(
                report_deformer_attributes)
        self._report_blendshape_attributes_btn.subscribe(
            self.controller.report_blendshape_attributes)
