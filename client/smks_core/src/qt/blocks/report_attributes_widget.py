from qtpy.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QCheckBox
from qtpy.QtCore import Signal

from smks_core.src.maya.core.nodes.dag.shapes.enums import MayaShapeType
from smks_core.src.pymel.core.deformer_utils import report_deformer_attributes
from smks_core.src.maya.core.nodes.dag.transforms.enums import MayaXform
from smks_core.src.models.extendable_model import ExtendableModel
from smks_core.src.smks_utils.python import check_type
from smks_core.src.qt.blocks.item_input_widget import ItemInputWidget
from smks_core.src.qt.signals import ItemChange
from smks_core.src.qt.widgets.buttons.smart_button import SmartButton


class ReportAttributesWidgetModel(ExtendableModel):
    def __init__(self):
        super().__init__()
        self.deformer = ''
        self.dest_item = ''


class ReportAttributesWidget(QWidget):
    """Report Attributes Widget."""
    non_linear_deform_handle_changed = Signal(ItemChange)
    non_linear_attribute_holder_proxy_changed = Signal(ItemChange)
    report_deformer_attributes_clicked = Signal()
    report_blendshape_attributes_clicked = Signal()

    def __init__(self, parent=None):
        """Constructor."""
        super().__init__(parent=parent)

        self.setLayout(QVBoxLayout())

        sub_layout = QHBoxLayout()
        self._deformer_holder = ItemInputWidget(
                icon='export',
                shape_type=(MayaShapeType.DEFORM_SQUASH,
                            MayaShapeType.DEFORM_BEND),
                multi=False)
        self._deformer_holder.item_changed.connect(
                self.non_linear_deform_handle_changed.emit)

        self._dest_item_holder = ItemInputWidget(
                label=' -> ', icon='import',
                transform_type=(MayaXform.TRANSFORM, MayaXform.JOINT))
        self._dest_item_holder.item_changed.connect(
                self.non_linear_attribute_holder_proxy_changed.emit)

        sub_layout.addWidget(self._deformer_holder)
        sub_layout.addWidget(self._dest_item_holder)

        self._explicit_name_box = QCheckBox('Use Explicit Long Name')
        self._explicit_name_box.setChecked(True)

        self._report_deformer_attributes_btn = SmartButton(icon='deformer')
        self._report_deformer_attributes_btn.clicked.connect(
                self.report_deformer_attributes_clicked)

        self._report_blendshape_attributes_btn = SmartButton(icon='blendshape')
        self._report_blendshape_attributes_btn.clicked.connect(
                self.report_blendshape_attributes_clicked)

        self.layout().addLayout(sub_layout)
        self.layout().addWidget(self._explicit_name_box)
        self.layout().addWidget(self._report_deformer_attributes_btn)
        self.layout().addWidget(self._report_blendshape_attributes_btn)


    # region Properties
    @property
    def use_explicit_long_names(self):
        return self._explicit_name_box.isChecked()

    @property
    def deformer(self):
        return self._deformer_holder.get()

    @property
    def dest_item(self):
        return self._dest_item_holder.get()
    # endregion

    def set_use_explicit_long_names_state(self, state: bool):
        check_type(state, bool, 'state')
        self._explicit_name_box.setChecked(state)

    def set_controller(self):
        """
        TODO - Use Signals instead of set_controller method
        Returns:

        """
        raise DeprecationWarning('Please use signals instead')

        self._deformer_holder.set(self.model.deformer)
        self._dest_item_holder.set(self.model.dest_item)
        self._report_deformer_attributes_btn.subscribe(
                report_deformer_attributes)
        self._report_blendshape_attributes_btn.subscribe(
            self.controller.report_blendshape_attributes)
